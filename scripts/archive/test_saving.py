# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""2026-12-29 存「Oyama's HRT Tracker」的来源时遇到的问题。离线运行：uv run scripts/archive/test_saving.py"""
import contextlib
import io
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import archive
import batch
import footnote
import internet_archive
import open_tab
import read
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

    def test_article_about_check_pages_is_not_one(self):
        def page(text, title="帖子"):
            return f"<html><head><title>{title}</title></head><body><article><p>{text}</p></article></body></html>".encode()

        talk = "这个网站的手机应用一直打不开，换了好几种办法都没有用，最后只好写信去问客服。" * 20
        for word in ("captcha", "Access Denied", "404 Not Found", "验证码", "完成验证", "请稍候"):
            self.assertFalse(looks_blocked(page(f"{talk}页面上写着{word}。")), word)
            self.assertTrue(looks_blocked(page(f"{word}。" + "本站的介绍和页脚文字。" * 12)), word)
        for word in ("当前网络存在风险", "本帖要求阅读权限高于 10 才能浏览"):  # 文章里不会这么写，再长也算
            self.assertTrue(looks_blocked(page(f"{word}。{talk}")), word)

    def test_small_print_only_gets_a_reminder_when_reading(self):
        for word, certain in (("现在就去完成验证", False), ("正在加载，请稍候", False), ("complete the captcha", True)):
            body = f"<html><head><title>帖子</title></head><body><article><p>{'有了邮箱还要强制验证手机，理由是什么呢？' * 15}</p><p>{word}</p></article></body></html>"
            why, sure = read.problem(*read.whole_text(body), body.encode())
            self.assertEqual((bool(why), sure), (True, certain), word)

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

    def test_saved_snapshot_survives_a_captcha_stop(self):
        """停在人机验证后重跑，接着用已经存好的，不再提交；存完就不留了。"""
        page = "<html><body><p>很短的一页，只有这么一句话，再加上这一句，凑够五十个字，但是不到一百五十个字，所以拿不准存全了没有。</p></body></html>".encode()
        link = f"https://web.archive.org/web/{internet_archive.utc(time.time())}/https://a.example/1"
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))

        def run(at, saved=link):
            source, other = (archive.Source(f"https://a.example/{n}", body=page, content_type="text/html", plain=True) for n in (1, 2))
            qwen = MagicMock()
            qwen.available.return_value = False
            with (patch.object(internet_archive, "UNFINISHED", folder / "u"), patch.object(archive, "download_original", return_value=False),
                  patch.object(archive.footnote_mod, "policy_entry", return_value=("可", "可", "")), patch.object(archive, "ia_existing", return_value=[]),
                  patch.object(archive, "ia_save", return_value=saved) as save, patch.object(archive.sites, "stopped", return_value=""),
                  patch.object(archive.sites, "remember"), patch.object(archive, "fetch_new_snapshot", return_value=(page, "text/html")),
                  patch.object(archive, "first_capture", return_value=""), patch.object(archive, "lost_images", return_value=(0, 0)),
                  patch.object(archive, "at_save", side_effect=at)):
                with contextlib.suppress(archive.CaptchaNeeded):
                    archive.process_all([source, other], {}, qwen, False, True)
            return source, save.call_count, len(list(folder.glob("u/*")))

        done, stop = ("https://archive.today/2026.12.30-000000/x", "https://archive.today/AbCdE"), archive.CaptchaNeeded()
        self.assertEqual(run([done, stop])[1:], (2, 2))  # 停在附件上，来源本身存好的也留着
        source, submitted, left = run([stop])
        self.assertEqual((source.ia, submitted, left), (link, 0, 2))
        source, submitted, left = run([done, done])
        self.assertEqual((source.ia, source.stale, submitted, left), (link, "", 0, 0))
        self.assertEqual(run([done, done])[1], 2)  # 存完以后再跑，就照常提交

    def test_unfinished_snapshot_expires(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(internet_archive, "UNFINISHED", folder))
        self.assertEqual(internet_archive.unfinished("u"), ("", 0.0))
        internet_archive.keep_unfinished("u", "快照", time.time() - 3600)
        self.assertEqual(internet_archive.unfinished("u")[0], "快照")
        internet_archive.keep_unfinished("u", "快照", time.time() - 90000)
        self.assertEqual(internet_archive.unfinished("u"), ("", 0.0))

    def test_full_for_today_uses_the_latest_snapshot(self):
        url = "https://a.example/?tab=1"
        said = {"message": "This URL has been already captured 5 times today, which is a daily limit we have set for that Resource type."}
        today, before = (time.strftime("%Y%m%d%H%M%S", time.gmtime(time.time() - ago)) for ago in (3600, 200000))
        status = json.dumps({"status": "error", "status_ext": "error:too-many-daily-captures", "message": "x"}).encode()
        for answers, stamp, expected in (([said], today, today), ([said], before, ""), ([{"job_id": "1"}], today, today)):
            landed = f"https://web.archive.org/web/{stamp}id_/{url}"
            with (patch.object(internet_archive.ia_queue, "run", side_effect=[*answers, landed]), patch.object(internet_archive.time, "sleep"),
                  patch.object(internet_archive, "fetch", return_value=(status, ""))):
                save = lambda: internet_archive._ia_save(url, {"IA_ACCESS_KEY": "", "IA_SECRET_KEY": ""}, True)  # noqa: E731
                if expected:
                    self.assertEqual(save(), f"https://web.archive.org/web/{stamp}/{url}")
                else:
                    with self.assertRaisesRegex(RuntimeError, "5 times today"):
                        save()

    def test_first_capture_of_the_same_save(self):
        submitted, url = 1798551855, "https://a.example/"  # 2026-12-29 13:44:15 UTC
        late = "https://web.archive.org/web/20261229134432/" + url

        def ask(*stamps):
            replies = [contextlib.nullcontext(MagicMock(geturl=lambda s=s: f"https://web.archive.org/web/{s}id_/{url}")) for s in stamps]
            with patch.object(internet_archive, "open_direct_first", side_effect=replies), patch.object(internet_archive.time, "sleep"):
                return internet_archive.first_capture(url, late, submitted)

        early = "https://web.archive.org/web/20261229134417/" + url
        self.assertEqual(ask("20261229134417"), early)
        self.assertEqual(ask("20261228000000", "20261229134417"), early)  # 新的还没就绪，先给了以前的
        self.assertEqual(ask("20261229134432"), "")
        self.assertEqual(ask(*["20261228000000"] * 3), "")

    def test_earlier_capture_is_used_when_the_reported_one_is_a_fragment(self):
        good = f"<html><body><article><p>{'这一段写了演唱会的经过。' * 30}</p></article></body></html>".encode()
        other = f"<html><body><article><p>{'别的新闻里的另外一件事。' * 30}</p></article></body></html>".encode()
        late, early = (f"https://web.archive.org/web/{t}/https://a.example/1" for t in ("20261229134432", "20261229134417"))
        for earlier, expected in ((good, early), (other, "")):
            source = archive.Source("https://a.example/1", body=good, content_type="text/html", plain=True)
            with (patch.object(archive, "download_original", return_value=False), patch.object(archive.footnote_mod, "policy_entry", return_value=("可", "否", "")),
                  patch.object(archive, "ia_existing", return_value=[]), patch.object(archive, "ia_save", return_value=late), patch.object(archive.sites, "stopped", return_value=""),
                  patch.object(archive.sites, "remember") as remember, patch.object(archive, "fetch_new_snapshot", return_value=(other, "text/html")),
                  patch.object(archive, "first_capture", return_value=early), patch.object(archive, "fetch", return_value=(earlier, "text/html")),
                  patch.object(archive, "lost_images", return_value=(0, 0)), patch.object(archive, "at_old_note", return_value="")):
                archive.process(source, {}, MagicMock(), False)
            self.assertEqual(source.ia, expected)
            if expected:
                self.assertTrue(remember.call_args[0][2])

    def test_snapshot_without_the_recommendations_is_left_to_qwen(self):
        def page(*parts):
            return f"<html><body><article>{''.join(f'<p>{part}</p>' for part in parts)}</article></body></html>".encode()
        article = [f"第{n}段写了官网上线和封测预约的具体情况。" for n in range(12)]
        extra = [f"推荐帖子{n}说的是另一个游戏的更新内容。" for n in range(40)]
        for complete, expected in ((True, "ok"), (False, "incomplete")):
            qwen = MagicMock()
            qwen.ask.return_value = {"complete": complete, "reason": ""}
            self.assertEqual(verify(page(*article, *extra), page(*article), "text/html", qwen).status, expected)
            qwen.ask.assert_called_once()
        qwen = MagicMock()
        self.assertEqual(verify(page(*article, *extra), page(*[f"别的新闻第{n}段，和原来的网页没有关系。" for n in range(12)]), "text/html", qwen).status, "incomplete")
        qwen.ask.assert_not_called()

    def test_site_names_and_default_accounts(self):
        long = "米津玄師 official site「REISSUE RECORDS」 | ハチ（ Hachi ）/ 米津 玄師（Kenshi Yonezu）1991年3月10日生まれ。徳島県出身。"
        self.assertEqual(archive.short_site(long), "米津玄師 official site「REISSUE RECORDS」")
        self.assertEqual(archive.short_site("甲 | 乙"), "甲 | 乙")
        self.assertEqual(archive.short_site("长" * 80), "")
        for name, expected in (("Admin R2Xnmlin", ""), ("admin", ""), ("管理员", ""), ("Adminton Lee", "Adminton Lee"), ("洪素津", "洪素津")):
            self.assertEqual(archive.clean_author(name), expected)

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
        self.assertEqual(batch.split("https://a/ --zotero-folder Oyama's_X --title Bob's"), ["https://a/", "--zotero-folder", "Oyama's_X", "--title", "Bob's"])
        self.assertEqual(batch.split("https://a/?b=1&c=$d --title='甲 乙'"), ["https://a/?b=1&c=$d", "--title=甲 乙"])
        self.assertEqual(batch.split(batch.deferred.shlex.quote("https://a/O'B (1)")), ["https://a/O'B (1)"])
        with self.assertRaises(ValueError):
            batch.split("https://a/ --title '甲 乙")
        with self.assertRaisesRegex(SystemExit, "引号没有成对"):
            batch.parse("docs/a.md", ['a=https://a/ --title "甲'])
        items = ["a=https://a/", "docs/software/乙.md", "b=https://b/?x=1 --date 2026-12-29"]
        self.assertEqual(batch.parse("docs/a.md", items), [("docs/a.md", "a", "https://a/"), ("docs/software/乙.md", "b", "https://b/?x=1 --date 2026-12-29")])
        self.assertEqual([rest for *_, rest in batch.parse("docs/a.md", items, " --zotero-only")],
                         ["https://a/ --zotero-only", "https://b/?x=1 --date 2026-12-29 --zotero-only"])
        for wrong, said in ((["a=b"], "写成 键=网址"), (["a=https://a/", "docs/b.md", "a=https://b/"], "重复的键")):
            with self.assertRaisesRegex(SystemExit, said):
                batch.parse("docs/a.md", wrong)

    def test_batch_only_into_zotero(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(batch.channel_queue, "every", return_value=[]))
        with (patch.object(batch, "archive", return_value="好") as call, contextlib.redirect_stdout(io.StringIO()),
              patch.object(batch.sys, "argv", ["batch.py", "--zotero-only", "docs/a.md", folder, "a=https://a/", "docs/b.md", "b=https://b/"])):
            batch.main()
        self.assertEqual(sorted((c.args[0], *c.args[2:]) for c in call.call_args_list),
                         [("docs/a.md", "a", "https://a/ --zotero-only"), ("docs/b.md", "b", "https://b/ --zotero-only")])
        with patch.object(batch.sys, "argv", ["batch.py", "--zotero-only", "--list", "x.md"]), self.assertRaisesRegex(SystemExit, "不能加"):
            batch.main()

    def test_footnote_before_the_page_exists(self):
        self.assertEqual(footnote.existing_footnotes(Path("/没有/这一页.md")), {})

    def test_archive_link_is_added_next_to_the_channel_link(self):
        url, channel = "https://a.example/12345", "[Telegram 转存](https://t.me/ggame_archive/33)"
        snapshot = "[Internet Archive](https://web.archive.org/web/20261229132802/https://a.example/12345)"
        old = f"[^12345]: 甲, 《[乙]({url})》, 丙.（参照 2026-12-29, {channel}）附言：无法保存到 Internet Archive 或 Archive Today。\n"
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "a.md"
            page.write_text(old, encoding="utf-8")
            for links in ([snapshot], [snapshot, channel]):
                with patch.object(footnote, "fetch", return_value=({"url": url}, {}, [])), patch.object(footnote, "archive_links", return_value=links):
                    self.assertEqual(footnote.footnote("K", [], page), f"[^12345]: 甲, 《[乙]({url})》, 丙.（参照 2026-12-29, {snapshot}, {channel}）")

        with tempfile.TemporaryDirectory() as folder:  # 只写了一种存不了的旧附言
            page = Path(folder) / "a.md"
            page.write_text(f"[^12345]: 《[乙]({url})》.（参照 2026-12-23）附言：无法保存到 Internet Archive。\n", encoding="utf-8")
            with patch.object(footnote, "fetch", return_value=({"url": url}, {}, [])), patch.object(footnote, "archive_links", return_value=[snapshot]):
                self.assertEqual(footnote.footnote("K", [], page), f"[^12345]: 《[乙]({url})》.（参照 2026-12-23, {snapshot}）")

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
              patch.object(archive, "machine_lock"), patch.object(archive, "zot"), patch.object(archive.uses, "mark", return_value=()), patch.object(open_tab, "read", return_value=body),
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


def setUpModule():
    """不占用真实的 Internet Archive 队列，不碰没存完的记录。"""
    unittest.enterModuleContext(patch.object(internet_archive, "UNFINISHED", Path(unittest.enterModuleContext(tempfile.TemporaryDirectory()))))
    unittest.enterModuleContext(patch.object(internet_archive.ia_queue, "turn", side_effect=lambda _url: contextlib.nullcontext()))


if __name__ == "__main__":
    unittest.main()
