# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "playwright>=1.55", "cryptography>=45", "ruamel.yaml>=0.18"]
# ///
"""用真实链接试出来的特殊情况。离线运行：uv run scripts/archive/test_cases.py"""
import contextlib
import http.client
import io
import json
import socket
import unittest
import urllib.error
from unittest.mock import MagicMock, patch

import archive
import download
import verify
from metadata import clean_author

TEXT = "这是一段正文，写了活动时间和处理结果。" * 10


def page(title, text=TEXT):
    return f"<html><head><title>{title}</title></head><body><article><p>{text}</p></article></body></html>".encode()


class Cases(unittest.TestCase):
    def setUp(self):
        self.enterContext(contextlib.redirect_stderr(None))
        self.sleep = self.enterContext(patch.object(archive.time, "sleep"))

    def test_broken_download_is_an_ordinary_failure(self):
        with patch.object(download, "open_direct_first", side_effect=http.client.IncompleteRead(b"x", 9)) as get, self.assertRaises(OSError):
            archive.fetch("https://example.org/a.pdf")
        self.assertEqual(get.call_count, 3)

    def test_missing_domain_is_not_retried(self):
        with patch.object(download, "open_direct_first", side_effect=urllib.error.URLError(socket.gaierror(8, "x"))) as get, self.assertRaises(OSError):
            archive.fetch("https://no.example/")
        self.assertEqual(get.call_count, 1)

    def test_soft_404(self):
        for title in ("你似乎来到了没有知识存在的荒原 - 知乎", "条目不存在", "页面不存在 - 某网", "404 Not Found", "Page not found · GitHub", "抱歉，您访问的页面不存在", "404"):
            self.assertTrue(archive.looks_gone(page(title)), title)
        for title in ("为什么说自由不存在", "404 Media 报道审查", "这个条目不存在争议 - 某网", "关于已删除的帖子", ""):
            self.assertFalse(archive.looks_gone(page(title)), title)
        qwen = MagicMock()
        self.assertEqual(archive.verify(None, page("条目不存在"), "text/html", qwen).status, "incomplete")
        self.assertEqual(archive.verify(page("条目不存在"), page("条目不存在"), "text/html", qwen).status, "ok")  # --fresh 要存提示页

    def test_soft_404_written_in_the_body(self):
        body = page("国家新闻出版署", "").replace(b"<body>", "<body><h1>很抱歉，您访问的页面不存在或已删除！</h1>".encode())
        self.assertTrue(archive.looks_gone(body))
        self.assertFalse(archive.looks_gone(page("新闻", TEXT + "原帖已删除。")))

    def test_junk_original_does_not_reject_an_old_copy(self):
        qwen = MagicMock()
        qwen.ask.return_value = {"complete": True, "reason": "有正文"}
        junk = page("新闻", "来源：某科技 作者：某人 编辑：某某 浏览：加载中 休闲娱乐 综合热点资讯 单机游戏下载 好物推荐 游戏联运平台入口 更多精彩内容请看首页推荐栏目")
        self.assertEqual(archive.verify(junk, page("新闻", TEXT), "text/html", qwen).status, "ok")

    def meta(self, url, html, qwen=None):
        source = archive.Source(url)
        source.body, source.content_type = html.encode(), "text/html"
        archive.guess_metadata(source, qwen)
        return source

    def test_page_build_time_is_not_the_date(self):
        head = '<html><head><title>通知</title><meta name="others" content="页面生成时间 2026-08-11 09:41:54"><script src="/a.js?t=20260811094154"></script>'
        url = "https://www.gov.cn/zhengce/202308/content_1.htm"
        self.assertEqual(self.meta(url, f"{head}</head><body><p>{TEXT}</p></body></html>").date, "")
        self.assertEqual(self.meta(url, f'{head}<meta name="firstpublishedtime" content="2023-08-11-16:23:00"></head><body><p>{TEXT}</p></body></html>').date, "2023-08-11")

    def test_wechat_note_has_no_title(self):
        note = "今天的事情没有想到会发展到这个程度，很多陌生人来表示支持。" * 5
        source = self.meta("https://mp.weixin.qq.com/s/x", f"<html><head><title></title><meta property=\"og:title\" content=\"{note}\\n\\n第二段\"></head>"
                           "<body><a href='https://mp.weixin.qq.com'>微信扫一扫</a><script>a={nick_name: '某号',\n round_head_img: ''}</script></body></html>")
        self.assertEqual((source.title, source.author), (note[:60] + "……", "某号"))
        self.assertIn("第二段", archive.page_text(source.body))

    def test_site_name_is_not_a_title(self):
        html = f"<html><head><title>Reddit</title></head><body><p>{TEXT}</p></body></html>"
        self.assertNotEqual(self.meta("https://www.reddit.com/r/a/comments/1/some_post", html).title, "Reddit")
        head = html.replace("</head>", '<meta property="og:title" content="r/a - 某个帖子"></head>')
        self.assertEqual(self.meta("https://www.reddit.com/r/a/comments/1/some_post", head).title, "某个帖子")
        self.assertEqual(self.meta("https://www.reddit.com/", html).title, "Reddit")

    def test_names_that_are_not_authors(self):
        for name, wanted in (("责任编辑：甲", ""), ("作者：甲", "甲"), ("编辑部", "编辑部")):
            self.assertEqual(clean_author(name), wanted)
        steam = self.meta("https://store.steampowered.com/app/1/", '<html><head><meta property="og:title" content="Save 70% on Game IV on Steam"></head><body></body></html>')
        self.assertEqual(steam.title, "Game IV on Steam")

    def test_qwen_is_asked_again(self):
        def reply(text):
            return contextlib.nullcontext(io.BytesIO(json.dumps({"choices": [{"message": {"content": text}}]}).encode()))
        good = reply('{"complete": true}')
        for first in (TimeoutError("timed out"), reply("   "), reply('{"title": "他说"好""}')):
            with (patch.object(verify, "LOCAL") as service, patch.object(verify, "machine_lock", return_value=contextlib.nullcontext()),
                  patch.object(verify, "log")):
                service.open.side_effect = [first, good]
                self.assertEqual(verify.Qwen({"QWEN_BASE": "http://x", "QWEN_MODEL": "m"}).ask("s", "u"), {"complete": True})
                self.assertEqual(service.open.call_count, 2)
            good = reply('{"complete": true}')

    def test_xiaohongshu_note(self):
        address = "https://www.xiaohongshu.com/explore/6b2fed8c000000001600be6c"
        source = archive.Source(address + "?xsec_token=AB=&xsec_source=pc_feed")
        archive.site_metadata(source, '<meta property=og:title content="第一段 有空格 \t 第二段 - 小红书">')
        self.assertEqual((source.title, source.date, source.site, source.cited), ("第一段 有空格", "2026-12-27", "小红书", address))
        self.assertEqual(archive.Source("https://a.org/1?xsec_token=1").cited, "https://a.org/1?xsec_token=1")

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

    def test_same_check_page_on_both_sides_is_not_a_match(self):
        check = page("", "正在进行安全检测... 为保障您的访问安全，系统正在检测当前网络环境，该过程通常需要几秒钟，请耐心等待，完成后会自动跳转")
        self.assertTrue(archive.looks_blocked(check))
        other = page("", "系统正在确认当前网络环境是否正常，该过程通常需要几秒钟时间，请耐心等待，完成以后网页会自动跳转到您要看的内容")
        qwen = MagicMock()
        qwen.ask.return_value = {"complete": False, "reason": "提示页"}
        self.assertEqual(archive.verify(other, other, "text/html", qwen).status, "incomplete")

    def test_gbk_page_that_claims_utf8(self):
        html = f'<html><meta charset="utf-8"><title>老网页</title><body><p>{TEXT}</p></body></html>'
        self.assertIn(TEXT, archive.decode_html(html.encode("gb18030")))
        self.assertIn("老网页", archive.decode_html(html.encode() + b"\xff\xfe"))  # 只有个别坏字节，仍按 UTF-8

    def test_number_that_looks_like_an_old_date(self):
        from metadata import url_date
        self.assertEqual((url_date("https://a.com/topic/19300711"), url_date("https://a.com/20170711/1")), ("", "2017-07-11"))

    def test_script_only_page_is_opened_in_chrome(self):
        shell = b"<html><body><div id=app></div><script src=a.js></script></body></html>"
        source = archive.Source("https://example.org/a")
        with patch.object(archive, "fetch", return_value=(shell, "text/html")), patch.object(archive, "headless_fetch", return_value=page("题")):
            archive.download_original(source)
        self.assertIn(TEXT, archive.page_text(source.body))

    def test_weibo_visitor_page_is_blocked(self):
        self.assertTrue(archive.looks_blocked(page("Sina Visitor System", "<script>" + "var a = 1;" * 900 + "</script>")))


if __name__ == "__main__":
    unittest.main()
