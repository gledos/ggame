# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "playwright>=1.55", "cryptography>=45", "requests>=2.32", "pillow", "zhconv>=1.4"]
# ///
"""两种网络存档都没存成时，单页文件怎样列入待发、发到频道、写进脚注。离线运行：uv run scripts/archive/test_channel.py"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import archive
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
        for name in ("LEDGER", "PREVIEWS", "PENDING"):
            self.enterContext(patch.object(telegram, name, self.folder / f"{name}.json"))
        self.page = self.folder / "页面.md"
        self.page.write_text(f"正文[^a]\n\n[^a]: 甲, 《[题]({URL})》, 例子.（参照 2026-12-29）附言：无法保存到 Internet Archive 或 Archive Today。\n", encoding="utf-8")

    def source(self, body=HTML.encode(), kind="text/html", **values):
        return archive.Source(URL, "题", "甲", "例子", "2026-12-28", body=body, content_type=kind, key="KEY", **values)

    def queue(self, saved=HTML, source=None, policy=("可", "可"), skip_at=False):
        source = source or self.source()
        with (patch.object(archive, "headless_page") as self.browser, patch.object(archive, "HeadlessTab"),
              patch.object(archive, "singlefile_snapshot", return_value=saved.encode()) as self.snapshot,
              patch.object(archive.footnote_mod, "archive_policy", return_value=policy)):
            archive.channel_step(source, self.page, skip_at)
        return source

    def telegram(self, *args):
        with (patch("sys.argv", ["telegram.py", *args]), patch.object(telegram, "open_bot") as bot, patch.object(telegram, "machine_lock"),
              patch.object(telegram, "send", return_value=30) as self.send, patch.object(telegram, "send_preview", return_value=None),
              patch.object(telegram, "retry_previews"), patch.object(footnote, "open_zotero"), patch.object(telegram.zot, "add_link") as self.link):
            bot.return_value.channel = "@test"
            telegram.main()

    def test_public_copy_never_uses_the_login(self):
        self.queue(source=self.source(body=HTML.replace("<p>", "<p>我的账号名").encode()))
        self.browser.assert_called_once_with(embed=True)  # 不带 Cookie
        self.assertIs(self.snapshot.call_args.kwargs["insertSingleFileComment"], False)
        self.assertNotIn("我的账号名", Path(channel_queue.every()[0]["file"]).read_text(encoding="utf-8"))

    def test_login_only_page_gets_no_file(self):
        for saved in ("<!DOCTYPE html><html><body>请登录</body></html>", HTML.replace(TEXT, "推荐阅读另外一些完全无关的文章，看看大家在说什么。" * 8)):
            source = self.queue(saved=saved)
            self.assertEqual(channel_queue.every(), [])
            self.assertIn("没有可以发到频道的单页文件", source.notes[-1])
        source = self.source()
        source.url = "https://weibo.com/1/A"  # telegram.py 自己能取正文，照样列入
        self.queue(saved="", source=source)
        self.assertEqual(channel_queue.every()[0]["file"], "")

    def test_blocked_browser_uses_the_plain_download(self):
        source = self.source(plain=True)
        with patch.object(archive, "public_page", side_effect=[b"<!DOCTYPE html><html><body>Just a moment</body></html>", HTML.encode()]) as page:
            self.assertEqual(archive.public_copy(source), (HTML.encode(), ".html"))
            self.assertEqual(page.call_args_list[1].args, (URL, source.body, "text/html"))
        with patch.object(archive, "public_page", side_effect=[b""]):  # 登录后得到的 body 不能拿来公开
            self.assertEqual(archive.public_copy(self.source())[0], b"")

    def test_lazy_images_are_loaded_and_scripts_dropped(self):
        page = archive.still_page(b'<script>go()</script><img class="a" src="blank.gif" data-src="/real.jpg"><img src="/b.jpg" loading="lazy" srcset="x 2x">')
        self.assertEqual(page, b'<img src="/real.jpg" class="a" data-src="/real.jpg"><img src="/b.jpg" srcset="x 2x">')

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

    def test_preview_then_send_then_footnote(self):
        self.queue()
        with self.assertRaisesRegex(SystemExit, "还没有预览"):
            self.telegram(URL)
        self.telegram(URL, "--dry-run")
        self.send.assert_not_called()
        self.assertIn("单页文件：", self.out.getvalue())
        self.telegram(URL)
        post = self.send.call_args.args[1]
        self.assertEqual((post.title, post.author, [p.name for p in post.files]), ("题", "甲", ["题.html"]))
        self.link.assert_called_once_with("KEY", "Telegram 转存", "https://t.me/test/30")
        self.assertIn("（参照 2026-12-29, [Telegram 转存](https://t.me/test/30)）附言：", self.page.read_text(encoding="utf-8"))
        self.assertEqual(channel_queue.every(), [])

    def test_interrupted_run_is_finished_without_sending_again(self):
        self.queue()
        telegram.write_json(telegram.LEDGER, {URL: "https://t.me/test/9"})
        self.telegram(URL)
        self.send.assert_not_called()
        self.assertIn("https://t.me/test/9", self.page.read_text(encoding="utf-8"))
        self.assertEqual(channel_queue.every(), [])

    def test_numbers_in_the_page_stop_it(self):
        self.queue(saved=HTML.replace("</body>", "<footer>联系 138" + "0" * 8 + "</footer></body>"))
        with self.assertRaisesRegex(SystemExit, "手机号"):
            self.telegram(URL, "--dry-run")
        self.assertFalse(channel_queue.every()[0]["previewed"])

    def test_known_site_falls_back_to_the_file(self):
        self.queue()
        item = channel_queue.every()[0]
        with patch.object(channel_queue, "site_name", return_value="微博"), \
                patch.object(telegram, "parser_for", return_value=MagicMock(side_effect=SystemExit("没有解析成功"))):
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

    def test_new_footnote_keeps_the_note(self):
        data = {"url": "https://weibo.com/1/A", "title": "题", "accessDate": "2026-12-29"}
        child = [{"title": "Telegram 转存", "linkMode": "linked_url", "url": "https://t.me/test/1"}]
        with patch.object(footnote, "fetch", return_value=(data, {}, child)):
            line = footnote.footnote("KEY", [], None)
        self.assertTrue(line.endswith("（参照 2026-12-29, [Telegram 转存](https://t.me/test/1)）附言：无法保存到 Internet Archive 或 Archive Today。"), line)


class Refused(unittest.TestCase):
    def test_status_is_read_from_the_progress_page(self):
        self.assertEqual(archive.at_refused(WIP.format(403, URL), URL), 403)
        self.assertEqual(archive.at_refused(WIP.format(403, URL + "/style.css"), URL), 0)
        self.assertEqual(archive.at_refused(WIP.format(403, URL) + WIP.format(200, URL), URL), 0)  # 验证页后来放行了
        self.assertEqual(archive.at_refused(WIP.format(404, URL), URL), 0)

    def test_refusal_is_remembered_and_ends_early(self):
        clock = iter(range(0, 100000))
        tab = MagicMock()
        tab.__enter__.return_value = tab
        tab.state.return_value = (True, "https://archive.ph/wip/AbCdE", "")
        tab.html.return_value = WIP.format(403, URL)
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stderr(None), \
                patch.object(sites, "RESULTS", Path(folder) / "r.jsonl"), patch.object(archive, "BoxTab", return_value=tab), \
                patch.object(archive.time, "sleep"), patch.object(archive.time, "time", side_effect=lambda: next(clock)):
            for page in "12":
                tab.html.return_value = WIP.format(403, URL + page)
                with self.assertRaisesRegex(archive.SiteRefused, "403"):
                    archive.at_save(URL + page, TEXT)
            rows = sites.RESULTS.read_text(encoding="utf-8")
        self.assertEqual(rows.count('"service": "at"'), 2)

    def test_timeouts_do_not_stop_a_site(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(sites, "RESULTS", Path(folder) / "r.jsonl"):
            for page in "ab":
                sites.remember("ia", f"https://slow.org/{page}", False, "The target server didn't respond in time for https://slow.org/")
            self.assertEqual(sites.failing(), {})


if __name__ == "__main__":
    unittest.main()
