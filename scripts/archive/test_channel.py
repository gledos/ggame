# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "playwright>=1.55", "cryptography>=45", "requests>=2.32", "pillow", "zhconv>=1.4", "ruamel.yaml>=0.18"]
# ///
"""两种网络存档都没存成时，单页文件怎样列入待发、发到频道、写进脚注。离线运行：uv run scripts/archive/test_channel.py"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import archive
import archive_today as at
import capture
import channel_queue
import footnote
import sites
import telegram

URL = "https://example.org/news/1"
TEXT = "这是一段公开网页的正文，写了活动时间和处理结果。" * 8
HTML = f"<!DOCTYPE html><html><head><title>题</title></head><body><article><p>{TEXT}</p></article></body></html>"
WIP = '<table><tr><td>{}</td><td>text/html</td><td>1656</td><td>GET</td><td><a href="x">{}</a></td></tr></table>'


class Channel(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.out = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.out))
        self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.enterContext(patch.object(channel_queue, "FOLDER", self.folder / "channel"))
        self.enterContext(patch.object(sites, "RESULTS", self.folder / "results.jsonl"))
        for name in ("LEDGER", "PREVIEWS", "PENDING", "SENDING"):
            self.enterContext(patch.object(telegram, name, self.folder / f"{name}.json"))
        self.page = self.folder / "页面.md"
        self.page.write_text(f"正文[^a]\n\n[^a]: 甲, 《[题]({URL})》, 例子.（参照 2026-12-29）\n", encoding="utf-8")

    def source(self, body=HTML.encode(), kind="text/html", **values):
        return archive.Source(URL, "题", "甲", "例子", "2026-12-28", body=body, content_type=kind, key="KEY", **values)

    def queue(self, saved=HTML, source=None, policy=("可", "可"), skip_at=False):
        source = source or self.source()
        with (patch.object(capture, "headless_page") as self.browser, patch.object(capture, "HeadlessTab"),
              patch.object(capture, "singlefile_snapshot", return_value=saved.encode()) as self.snapshot,
              patch.object(archive.footnote_mod, "archive_policy", return_value=policy)):
            archive.channel_step(source, self.page, skip_at)
        return source

    def telegram(self, *args, preview=None):
        with (patch("sys.argv", ["telegram.py", *args]), patch.object(telegram, "open_bot") as bot, patch.object(telegram, "machine_lock"),
              patch.object(telegram, "send", return_value=30) as self.send, patch.object(telegram, "send_preview", side_effect=preview, return_value=None),
              patch.object(telegram, "retry_previews") as self.retry, patch.object(footnote, "open_zotero"), patch.object(telegram.zot, "add_link") as self.link):
            bot.return_value.channel = "@test"
            telegram.main()

    def test_old_copy_is_looked_at_before_sending(self):
        self.assertIn("直接发", self.queue().notes[-1])
        said = self.queue(source=self.source(look=True)).notes[-1]
        self.assertIn("先别发", said)
        self.assertIn("--discard", said)

    def test_login_copy_is_the_last_resort(self):
        mine = HTML.replace("<p>", "<p>我的账号名").encode()
        self.queue(source=self.source(body=mine))
        self.browser.assert_called_once_with(embed=True)
        self.assertNotIn("我的账号名", Path(channel_queue.every()[0]["file"]).read_text(encoding="utf-8"))
        self.queue(saved="<!DOCTYPE html><html><body>请登录</body></html>", source=self.source(body=mine))
        self.assertEqual(Path(channel_queue.every()[0]["file"]).read_bytes(), mine)

    def test_nothing_readable_gets_no_file(self):
        source = self.queue(saved="", source=self.source(body=None))
        self.assertEqual(channel_queue.every(), [])
        self.assertIn("没有可以发到频道的单页文件", source.notes[-1])
        source = self.source(body=None)
        source.url = "https://weibo.com/1/A"  # telegram.py 自己能取正文，照样列入
        self.queue(saved="", source=source)
        self.assertEqual(channel_queue.every()[0]["file"], "")

    def test_blocked_browser_uses_the_plain_download(self):
        source = self.source(plain=True)
        with patch.object(archive, "public_page", side_effect=[b"<!DOCTYPE html><html><body>Just a moment</body></html>", HTML.encode()]) as page:
            self.assertEqual(archive.public_copy(source), (HTML.encode(), ".html"))
            self.assertEqual(page.call_args_list[1].args, (URL, source.body, "text/html"))

    def test_lazy_images_are_loaded_and_scripts_dropped(self):
        page = capture.still_page(b'<script>go()</script><img class="a" src="blank.gif" data-src="/real.jpg"><img src="/b.jpg" loading="lazy" srcset="x 2x">')
        self.assertEqual(page, b'<img src="/real.jpg" class="a" data-src="/real.jpg"><img src="/b.jpg" srcset="x 2x">')

    def test_lost_images_matter_only_when_images_were_used(self):
        for uses, queued in (((), 1), (("text", "image"), 1), (("text",), 0)):  # 没有标过的照旧列入
            self.queue(source=self.source(ia="https://web.archive.org/web/1/x", lost="漏了图", uses=uses))
            self.assertEqual(len(channel_queue.every()), queued, uses)
        self.queue(source=self.source(uses=("text",)))  # 两种都没存成，只用文字也要发
        self.assertEqual(len(channel_queue.every()), 1)

    def test_only_when_both_archives_failed(self):
        self.queue(skip_at=True)  # 还没试过 archive.today
        self.queue(policy=("否", "略"))
        self.assertEqual(channel_queue.every(), [])
        self.queue(skip_at=True, policy=("否", "否"))
        self.assertEqual(len(channel_queue.every()), 1)
        self.queue(source=self.source(ia="https://web.archive.org/web/1/x"))  # 后来存成了
        self.assertEqual(channel_queue.every(), [])

    def test_pdf_is_sent_as_it_is(self):
        self.queue(source=self.source(body=b"%PDF-1", kind="application/pdf"))
        self.browser.assert_not_called()
        self.assertTrue(channel_queue.every()[0]["file"].endswith("题.pdf"))

    def test_dry_run_sends_nothing(self):
        self.queue()
        self.telegram(URL, "--dry-run")
        self.send.assert_not_called()
        self.assertIn("单页文件：", self.out.getvalue())
        self.assertEqual(len(channel_queue.every()), 1)

    def test_send_then_footnote(self):
        self.queue()
        self.telegram(URL)
        post = self.send.call_args.args[1]
        self.assertEqual((post.title, post.author, [p.name for p in post.files]), ("题", "甲", ["题.html"]))
        self.link.assert_called_once_with("KEY", "Telegram 转存", "https://t.me/test/30")
        self.assertIn("（参照 2026-12-29, [Telegram 转存](https://t.me/test/30)）", self.page.read_text(encoding="utf-8"))
        self.assertEqual(channel_queue.every(), [])

    def test_interrupted_run_is_finished_without_sending_again(self):
        self.queue()
        telegram.write_json(telegram.LEDGER, {URL: "https://t.me/test/9"})
        self.telegram(URL)
        self.send.assert_not_called()
        self.assertIn("https://t.me/test/9", self.page.read_text(encoding="utf-8"))
        self.assertEqual(channel_queue.every(), [])

    def test_footnote_does_not_wait_for_previews(self):
        self.queue()
        telegram.write_json(telegram.PENDING, {"5": {"link": URL, "title": "", "text": "", "tries": 0, "next": 0}})  # 以前的消息在等预览
        with patch.object(telegram.subprocess, "Popen"), self.assertRaises(KeyboardInterrupt):
            self.telegram(URL, preview=KeyboardInterrupt)  # 等预览时被中断
        self.assertIn("https://t.me/test/30", self.page.read_text(encoding="utf-8"))
        self.assertEqual(channel_queue.every(), [])
        self.retry.assert_not_called()
        with patch.object(telegram.subprocess, "Popen") as background:
            self.telegram(URL)
        background.assert_called_once()

    def test_half_sent_post_is_not_sent_again(self):
        self.queue()
        telegram.write_json(telegram.SENDING, {URL: "2027-01-01 11:36"})
        with self.assertRaisesRegex(SystemExit, "--sent"):
            self.telegram(URL)
        self.send.assert_not_called()
        self.telegram(URL, "--sent", "https://t.me/test/8")
        self.send.assert_not_called()
        self.assertIn("https://t.me/test/8", self.page.read_text(encoding="utf-8"))
        self.assertEqual(telegram.read_json(telegram.SENDING), {})

    def test_known_site_falls_back_to_the_file(self):
        self.queue()
        item = channel_queue.every()[0]
        with patch.object(telegram.site_rules, "site_name", return_value="微博"), \
                patch.object(telegram.site_rules, "poster", return_value=MagicMock(side_effect=SystemExit("没有解析成功"))):
            self.assertEqual(telegram.parse(URL, item, self.folder).files, [Path(item["file"])])
            with self.assertRaises(SystemExit):
                telegram.parse(URL, None, self.folder)

    def test_discard(self):
        self.queue()
        self.telegram(URL, "--discard")
        self.assertEqual(channel_queue.every(), [])

    def test_footnote_with_other_links_is_left_alone(self):
        self.page.write_text(f"[^a]: 《[题]({URL})》.（参照 2026-12-29, [Archive Today](https://archive.today/1/x)）\n", encoding="utf-8")
        before = self.page.read_text(encoding="utf-8")
        self.assertEqual(footnote.add_telegram(self.page, URL, "https://t.me/test/1"), "")
        self.assertEqual(self.page.read_text(encoding="utf-8"), before)

    def test_lost_images_add_a_second_copy(self):
        line = f"[^a]: 《[题]({URL})》.（参照 2026-12-29, [Archive Today](https://archive.today/1/x), [Zotero](https://z.org/1)）\n"
        self.page.write_text(line, encoding="utf-8")
        source = self.source()
        source.at, source.lost = ("long", "short"), "archive.today 漏了 2 张图"
        self.queue(source=source)
        self.assertEqual(channel_queue.every()[0]["why"], source.lost)
        for _ in range(2):  # 重跑不会再加一次
            footnote.add_telegram(self.page, URL, "https://t.me/test/1", beside=True)
        self.assertIn("[Zotero](https://z.org/1), [Telegram 转存](https://t.me/test/1)）", self.page.read_text(encoding="utf-8"))
        self.assertEqual(self.page.read_text(encoding="utf-8").count("t.me/test/1"), 1)

    def test_new_footnote_has_no_note(self):
        data = {"url": "https://weibo.com/1/A", "title": "题", "accessDate": "2026-12-29"}
        child = [{"title": "Telegram 转存", "linkMode": "linked_url", "url": "https://t.me/test/1"}]
        with patch.object(footnote, "fetch", return_value=(data, {}, child)):
            line = footnote.footnote("KEY", [], None)
        self.assertTrue(line.endswith("（参照 2026-12-29, [Telegram 转存](https://t.me/test/1)）"), line)


class Refused(unittest.TestCase):
    def test_status_is_read_from_the_progress_page(self):
        self.assertEqual(at.at_refused(WIP.format(403, URL), URL), 403)
        self.assertEqual(at.at_refused(WIP.format(403, URL + "/style.css"), URL), 0)
        self.assertEqual(at.at_refused(WIP.format(403, URL) + WIP.format(200, URL), URL), 0)  # 验证页后来放行了
        self.assertEqual(at.at_refused(WIP.format(404, URL), URL), 0)

    def test_refusal_is_remembered_and_ends_early(self):
        clock = iter(range(0, 100000))
        tab = MagicMock()
        tab.__enter__.return_value = tab
        tab.state.return_value = (True, "https://archive.ph/wip/AbCdE", "")
        tab.html.return_value = WIP.format(403, URL)
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stderr(None), \
                patch.object(sites, "RESULTS", Path(folder) / "r.jsonl"), patch.object(sites, "STALL", Path(folder) / "s.json"), \
                patch.object(at, "BoxTab", return_value=tab), \
                patch.object(at.time, "sleep"), patch.object(at.time, "time", side_effect=lambda: next(clock)):
            for page in "12":
                tab.html.return_value = WIP.format(403, URL + page)
                with self.assertRaisesRegex(at.SiteRefused, "403"):
                    at.at_save(URL + page, TEXT)
            rows = sites.RESULTS.read_text(encoding="utf-8")
        self.assertEqual(rows.count('"service": "at"'), 2)

    def test_timeouts_do_not_stop_a_site(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(sites, "RESULTS", Path(folder) / "r.jsonl"):
            for page in "ab":
                sites.remember("ia", f"https://slow.org/{page}", False, "The target server didn't respond in time for https://slow.org/")
            self.assertEqual(sites.failing(), {})


if __name__ == "__main__":
    unittest.main()
