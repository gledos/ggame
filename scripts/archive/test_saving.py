# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""2026-12-29 存「Oyama's HRT Tracker」的来源时遇到的问题。离线运行：uv run scripts/archive/test_saving.py"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import archive
import batch
import footnote
import internet_archive
import open_tab
import site_rules
from judge import looks_blocked, page_text
from post import Post
from verify import verify

CLOSED = ("<html><head><title>HRT 记录</title></head><body><main><h1>网站已停止服务</h1><p>本网站已不再提供服务，目前仅可下载您的数据。</p>"
          "<p>请立即下载您的完整数据，并妥善保存该文件。</p><p>此浏览器中没有未登录时保存的用药记录或化验结果。</p>"
          "<h2>云端备份</h2><p>如果您使用账户，请登录，以便将账户中的记录与云端备份一并包含在文件中。</p>"
          "<p>数据下载入口会保留一段时间，之后服务器上的记录将全部删除，无法恢复。</p></main></body></html>").encode()
SHELL = b"<html><head><script>1</script></head><body><noscript>You need to enable JavaScript to run this app.</noscript></body></html>"
TWEET = "https://x.com/someone/status/2137525356894814638"


class Saving(unittest.TestCase):
    def setUp(self):
        self.enterContext(contextlib.redirect_stderr(io.StringIO()))

    def test_login_mentioned_in_passing_is_not_a_login_page(self):
        self.assertFalse(looks_blocked(CLOSED))
        for text in ("请登录后查看", "如果您已有账号，请登录", "本内容需登录。如果您已有账号，请登录。" + "热门推荐" * 5,
                     "请登录后查看全文。" + "这里是网站介绍和页脚的各种文字。" * 12):
            self.assertTrue(looks_blocked(f"<html><body><p>{text}</p></body></html>".encode()), text)

    def test_snapshot_that_needs_scripts_is_opened_in_chrome(self):
        source = archive.Source("https://a.example/")
        source.body, source.ia = CLOSED, "https://web.archive.org/web/20261229115128/https://a.example/"
        self.assertEqual(verify(CLOSED, SHELL, "text/html", MagicMock()).status, "incomplete")
        with patch.object(archive, "public_page", return_value=CLOSED) as opened:
            self.assertEqual(archive.verify_rendered(source, MagicMock()).status, "ok")
        self.assertIn("/web/20261229115128if_/", opened.call_args[0][0])
        for shown in (b"", SHELL):
            with patch.object(archive, "public_page", return_value=shown):
                self.assertIsNone(archive.verify_rendered(source, MagicMock()))

    def test_fresh_tells_when_the_snapshot_is_an_earlier_one(self):
        submitted = 1798547280  # 2026-12-29 12:28 UTC
        for stamp, minutes in (("20261229115238", 35), ("20261229122849", 0), ("20261229122700", 0)):
            self.assertEqual(internet_archive.minutes_old(f"https://web.archive.org/web/{stamp}/https://a.example/", submitted), minutes)
        source = archive.Source("u", body=b"x", ia="快照", stale="给的是 35 分钟前的快照")
        with patch.object(archive.footnote_mod, "archive_policy", return_value=("可", "可")):
            self.assertIn("35 分钟前", archive.not_saved(source, False))

    def test_github_dates_are_in_beijing_time(self):
        base = "https://github.com/a/b"
        for path, html in (("/pull/414", '<a class="Link--secondary js-timestamp"><relative-time datetime="2026-12-28T16:51:36Z" class="x">'),
                           ("/issues/4", '"updatedAt":"2026-12-30T01:00:00Z","datePublished":"2026-12-28T16:51:36Z"'),
                           ("/commit/10ee7b", '"authoredDate":"2026-12-29T00:51:42.000+08:00"'),
                           ("/releases/tag/v1", '<relative-time class="no-wrap" prefix="" datetime="2026-12-28T16:51:36Z"'),
                           ("", '"createdAt":"2026-12-28T16:51:36.000Z"')):
            self.assertEqual(site_rules.metadata(base + path, html), {"site": "GitHub", "date": "2026-12-29"}, path)
        self.assertEqual(site_rules.metadata(base + "/pulls", '"createdAt":"2026-12-28T16:51:36Z"'), {})

    def test_batch_reports_what_was_not_saved(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)

            def run(text):
                def fake(_command, stdout, **_options):
                    stdout.write(text)
                    return MagicMock(returncode=0)
                with patch.object(batch.subprocess, "run", side_effect=fake) as call:
                    return batch.archive("p.md", folder, "k", "https://a.example/"), call.called

            result, _ = run("没有存成：Zotero 里没有正文、没有网络存档（https://a.example/）\n[^a]: 甲\n")
            self.assertIn("没有存成", result)
            self.assertEqual(run("[^a]: 甲\n"), ("k [^a]: 甲", True))  # 没存成的会重跑
            self.assertEqual(run(""), ("k 已有脚注，跳过", False))

    def test_not_saved_ignores_sites_that_cannot_be_archived(self):
        for policy, expected in ((("可", "可"), "没有网络存档（u）"), (("否", "否"), "")):
            with patch.object(archive.footnote_mod, "archive_policy", return_value=policy):
                self.assertEqual(archive.not_saved(archive.Source("u", body=b"x"), False), expected)
                self.assertEqual(archive.not_saved(archive.Source("u", body=b"x"), True), "")

    def test_batch_arguments(self):
        self.assertEqual(batch.split("https://a/ --zotero-folder software/Oyama's_X --date 2026-12-29"),
                         ["https://a/", "--zotero-folder", "software/Oyama's_X", "--date", "2026-12-29"])
        self.assertEqual(batch.split("https://a/ --title '甲 乙' --author \"O'B\""), ["https://a/", "--title", "甲 乙", "--author", "O'B"])
        with self.assertRaisesRegex(SystemExit, "引号没有成对"):
            batch.parse(['a=https://a/ --title "甲'])

    def test_footnote_before_the_page_exists(self):
        self.assertEqual(footnote.existing_footnotes(Path("/没有/这一页.md")), {})

    def test_short_labels_get_a_number_only_when_taken(self):
        self.assertEqual(footnote.choose_label("https://github.com/a/b/pull/409", {}), ("409", False))
        self.assertEqual(footnote.choose_label("https://github.com/a/b/pull/409", {"409": "[x](https://b.example/409)"}), ("409-2", False))
        self.assertEqual(footnote.choose_label("https://a.example/12345678", {}), ("45678", False))

    def test_tweet_is_built_from_the_public_copy(self):
        made = Post(TWEET, "", "甲<乙>（@someone）", "2026-12-28 20:25", "突然停止服务，\"究竟\"发生了什么？\n无妄之灾 https://t.co/x")
        with patch.object(site_rules.x, "post", return_value=made):
            body = site_rules.x.page(TWEET)
        self.assertEqual(site_rules.metadata(TWEET, body.decode()),
                         {"date": "2026-12-28", "site": "X", "author": "甲<乙>", "title": '突然停止服务，"究竟"发生了什么？ 无妄之灾'})
        self.assertIn("无妄之灾", page_text(body))
        with patch.object(site_rules.x, "post", side_effect=SystemExit("没有返回推文")):
            self.assertEqual(site_rules.x.page(TWEET), b"")

    def test_tweet_title_in_a_chinese_browser(self):
        found = site_rules.metadata(TWEET, "<title>(3) X 上的 甲：“@b @c_1 我现在在等告知书” / X</title>")
        self.assertEqual((found["author"], found["title"]), ("甲", "我现在在等告知书"))

    def test_tweet_is_saved_as_a_post_without_title(self):
        source = archive.Source(TWEET, "正文", "甲", "X", "2026-12-28")
        with patch.object(archive.zot, "find_item", return_value=None), patch.object(archive.zot, "create_item", return_value="K") as made:
            archive.save_to_zotero(source, "folder", "2026-12-29")
        self.assertEqual((made.call_args[0][0]["itemType"], made.call_args[0][0]["forumTitle"]), ("forumPost", "X"))


class OpenTab(unittest.TestCase):
    TABS = "1\t11\thttps://x.com/someone/status/1\n1\t12\thttps://x.com/someone\n2\t21\thttps://a.example/b/#c\n"

    def test_only_the_exact_page_is_read(self):
        with patch.object(open_tab.subprocess, "run", return_value=MagicMock(returncode=0)), patch.object(open_tab, "osascript", return_value=self.TABS):
            self.assertEqual(open_tab.find("https://x.com/someone"), ("1", "12"))
            self.assertEqual(open_tab.find("https://a.example/b"), ("2", "21"))
            with self.assertRaises(open_tab.TabError):
                open_tab.find("https://x.com/some")

    def test_chrome_is_not_started(self):
        with (patch.object(open_tab.subprocess, "run", return_value=MagicMock(returncode=1)), patch.object(open_tab, "osascript") as script,
              self.assertRaises(open_tab.TabError)):
            open_tab.find("https://x.com/someone")
        script.assert_not_called()

    def test_open_tab_stays_in_zotero(self):
        argv = ["archive.py", TWEET, "--page", str(archive.ROOT / "docs/software/a.md"), "--open-tab", "--no-qwen"]
        body = f"<!DOCTYPE html><title>X 上的 甲：“锁推的正文” / X</title><p>{'锁推的正文。' * 5}</p>".encode()
        with (contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()), patch.object(archive.sys, "argv", argv),
              patch.object(archive.footnote_mod, "open_zotero"), patch.object(archive.footnote_mod, "footnote", return_value="[^a]: 甲"),
              patch.object(archive, "machine_lock"), patch.object(archive, "zot"), patch.object(open_tab, "read", return_value=body),
              patch.object(archive, "save_to_zotero", return_value="K") as saved, patch.object(archive, "process") as process,
              patch.object(archive, "channel_step") as channel):
            archive.main()
        process.assert_not_called()  # 不下载，也不提交网络存档
        channel.assert_not_called()
        self.assertEqual((saved.call_args[0][0].body, saved.call_args[0][0].author, saved.call_args[0][0].title), (body, "甲", "锁推的正文"))
        self.assertNotIn("没有存成", out.getvalue())

    def test_xiaohongshu_is_refused(self):
        with patch.object(open_tab, "find") as find:
            for host in ("www.xiaohongshu.com", "rednote.com"):
                with self.assertRaises(open_tab.TabError):
                    open_tab.read(f"https://{host}/explore/1")
        find.assert_not_called()


if __name__ == "__main__":
    unittest.main()
