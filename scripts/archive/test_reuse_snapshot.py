# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18"]
# ///
"""先沿用旧快照、没有才存新的。离线运行：uv run scripts/archive/test_reuse_snapshot.py"""
import contextlib
import gzip
import io
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import MagicMock, patch

import archive
import archive_today
import download
import internet_archive
import judge
import sites
from verify import Verdict

URL = "https://example.org/news/1"
NEW, OLD, OLDER = (f"https://web.archive.org/web/{t}/{URL}" for t in ("20261228000000", "20250101000000", "20240101000000"))
OK, BAD, UNSURE = (Verdict(s, s) for s in ("ok", "incomplete", "uncertain"))


class Tweets(unittest.TestCase):
    OLD, NEW = "1596535092595331072", "2004745211688128922"  # 2022-11、2025-12

    def find(self, tweet, *stamps):
        def listed(url, prefix=False, failed=None):
            self.asked.append(url.split("/")[2])
            self.assertTrue(prefix)
            return [f"https://web.archive.org/web/{t}/{url}{tail}" for t, tail in stamps if url.startswith("https://x.com")]

        self.asked = []
        with patch.object(internet_archive, "ia_existing", side_effect=listed):
            return [s[28:] for s in internet_archive.tweet_snapshots(f"https://x.com/a/status/{tweet}")]

    def test_new_tweets_are_looked_up_too(self):
        self.assertEqual(self.find(self.NEW, ("20261008035408", "")), [f"20261008035408/https://x.com/a/status/{self.NEW}"])
        self.assertEqual(self.asked, ["x.com"])  # 那时已经没有 twitter.com 网址
        self.find(self.OLD)
        self.assertEqual(self.asked, ["twitter.com", "mobile.twitter.com", "x.com"])

    def test_busy_is_not_the_same_as_none(self):
        failed = []
        with redirect_stderr(io.StringIO()), patch.object(internet_archive, "fetch", side_effect=OSError("503")):
            self.assertEqual(internet_archive.tweet_snapshots(f"https://x.com/a/status/{self.NEW}", failed), [])
        self.assertEqual(failed, [f"https://x.com/a/status/{self.NEW}"])

    def test_addresses_with_options_count_but_other_pages_do_not(self):
        found = self.find(self.OLD, ("20230101000000", "?s=20"), ("20230102000000", "/photo/1"), ("20230103000000", "9"), ("20230104000000", "/likes?s=20"))
        self.assertEqual(found, [f"20230101000000/https://x.com/a/status/{self.OLD}?s=20"])

    def test_periods_that_kept_the_text_come_first(self):
        shells = [(f"2025{m:02}01000000", "") for m in range(1, 9)]
        found = self.find(self.OLD, *shells, ("20230101000000", ""), ("20260922000000", ""))
        self.assertEqual([s[:8] for s in found], ["20230101", "20250101", "20250201", "20250301", "20260922"])

    def test_tweets_do_not_wait_for_archive_today(self):
        tweet = f"https://x.com/a/status/{self.NEW}"
        with patch.object(archive_today, "at_mementos", side_effect=OSError("太频繁")):
            self.assertTrue(archive_today.at_old_note(tweet).startswith(archive_today.TWEET_UNKNOWN))
            self.assertFalse(archive_today.at_old_note("https://example.org/1").startswith(archive_today.TWEET_UNKNOWN))
        for mementos, error, look in (([], None, False), (["https://archive.md/1"], None, True), (None, OSError("太频繁"), False)):  # 找到了才要先看
            source = archive.Source(tweet)
            with (redirect_stderr(io.StringIO()), patch.object(archive, "download_original", return_value=False), patch.object(archive, "tweet_snapshots", return_value=[]),
                  patch.object(archive_today, "at_mementos", return_value=mementos, side_effect=error)):
                archive.process(source, {}, MagicMock(), False)
            self.assertEqual(source.look, look)


class ReuseSnapshot(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        results = patch.object(sites, "RESULTS", Path(folder.name) / "site-results.jsonl")
        results.start()
        self.addCleanup(results.stop)
        self.enterContext(patch.object(archive, "first_capture", return_value=""))
        self.rendered = self.enterContext(patch.object(archive, "verify_rendered", return_value=None))

    @staticmethod
    def download(_source, _window=False):
        return False

    def run_process(self, existing, verdicts, save=NEW, failures=None, policy=("可", "可"), at=None, since="", **options):
        """verdicts：快照网址 → 核对结论。"""
        self.source = archive.Source(URL, "", "", "", "", since)
        self.source.body, self.source.content_type = b"original", "text/html"
        raw = {archive.ia_raw(url): url for url in verdicts}
        with (redirect_stderr(io.StringIO()),
              patch.object(archive, "download_original", side_effect=type(self).download),
              patch.object(archive.footnote_mod, "policy_entry", return_value=(*policy, "")),
              patch.object(archive, "ia_existing", side_effect=[existing]),
              patch.object(archive, "ia_save", side_effect=[save]) as self.save,
              patch.object(archive, "at_save", return_value=("long", "short"), side_effect=at) as self.at,
              patch.object(archive_today, "at_mementos", return_value=[]),
              patch.object(archive.time, "sleep"),
              patch.object(archive, "fetch", side_effect=(reply := self.fake_fetch(raw, failures or {}))),
              patch.object(internet_archive, "fetch", side_effect=reply),
              patch.object(archive, "verify", side_effect=lambda body, snap, *a: verdicts[snap.decode()])):
            archive.process(self.source, {"IA_ACCESS_KEY": "x"}, MagicMock(), False, **options)

    def test_good_old_snapshot_is_reused(self):
        self.run_process([OLD], {OLD: OK})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()
        self.at.assert_not_called()

    def test_listed_site_still_uses_old_snapshots(self):
        self.run_process([OLDER, OLD], {OLDER: BAD, OLD: OK}, policy=("否", "否"))
        self.assertEqual(self.source.ia, OLD)
        for existing, verdicts, failures in ([], {}, {}), ([OLD], {OLD: BAD}, {}), ([OLD], {OLD: OK}, {OLD: 99}):
            self.run_process(existing, verdicts, failures=failures, policy=("否", "可"))
            self.assertEqual(self.source.ia, "")  # 取不到、没核对过的也不采用
            self.save.assert_not_called()
            self.at.assert_called_once()

    def test_youtube_is_checked_by_video_not_by_text(self):
        def page(video, extra=""):
            return (f'<html><head><link rel="canonical" href="https://www.youtube.com/watch?v={video}"><meta name="title" content="标题 &amp; 甲">'
                    f'</head><body><script>var x={{"ownerChannelName":"频道\\u0026乙"}}</script>{extra}</body></html>').encode()
        qwen = MagicMock()
        qwen.available.return_value = False
        check = lambda original, saved: archive.verify(original, saved, "text/html", qwen).status  # noqa: E731
        self.assertEqual(judge.youtube_video(page("abcdefghijk").decode()), {"id": "abcdefghijk", "title": "标题 & 甲", "author": "频道&乙"})
        self.assertEqual((check(page("abcdefghijk"), page("abcdefghijk")), check(None, page("abcdefghijk"))), ("ok", "ok"))
        self.assertEqual(check(page("abcdefghijk"), page("zzzzzzzzzzz")), "incomplete")
        self.assertEqual(check(page("abcdefghijk"), b"<html><title>YouTube</title><body></body></html>"), "incomplete")

    def test_spread_covers_both_ends(self):
        self.assertEqual(archive.spread(list("abc"), 8), list("abc"))
        picked = archive.spread(list(range(100)), 8)
        self.assertEqual((len(set(picked)), picked[0], picked[-1]), (8, 0, 99))

    def test_empty_page_today_does_not_reject_old_snapshot(self):
        shell, old = b"<html><body><p>Sina Visitor System</p></body></html>", ("<html><body><article><p>" + "旧快照里保存着完整的正文内容。" * 40 + "</p></article></body></html>").encode()
        qwen = MagicMock()
        qwen.available.return_value = False
        self.assertEqual(archive.verify(shell, old, "text/html", qwen).status, "uncertain")

    def test_site_that_keeps_failing_is_not_submitted(self):
        sites.remember("ia", "https://www.example.org/a", False, "空白")
        sites.remember("ia", "https://www.example.org/a", False, "空白")  # 同一网址只算一次
        self.run_process([], {NEW: BAD})
        self.save.assert_called_once()  # 这次又存坏，凑满两个网址
        self.run_process([], {})
        self.save.assert_not_called()
        self.at.assert_called_once()
        self.run_process([], {NEW: OK}, fresh=True)  # --fresh 照样提交，存好了就重新算
        self.save.assert_called_once()
        self.assertEqual(sites.stopped("ia", URL), "")

    def test_site_that_worked_before_needs_three(self):
        sites.remember("ia", "https://example.org/ok", True)
        for page, stopped in ("a", False), ("b", False), ("c", True):
            sites.remember("ia", f"https://example.org/{page}", False, "空白")
            self.assertEqual(bool(sites.stopped("ia", URL)), stopped)

    def test_archive_today_stops_too(self):
        for page in "ab":
            sites.remember("at", f"https://example.org/{page}", False, "验证页")
        self.run_process([], {NEW: BAD})
        self.at.assert_not_called()

    def test_refused_snapshot_is_not_retried(self):
        """存下的就是 403：只取一次，记下来，不当成「存好了，暂时取不到」。"""
        refused = urllib.error.HTTPError(NEW, 403, "Forbidden", None, io.BytesIO(b"no"))
        with patch.object(internet_archive, "fetch", side_effect=refused) as fetch, patch.object(archive.time, "sleep"):
            with self.assertRaises(archive.SiteRefused):
                internet_archive.fetch_new_snapshot(NEW)
        self.assertEqual(fetch.call_count, 1)

    def test_dead_page_is_not_submitted(self):
        def dead(source, _window=False):
            source.body, source.dead = None, True
            return True
        with patch.object(ReuseSnapshot, "download", dead):
            self.run_process([], {})
        self.save.assert_not_called()
        self.assertEqual(self.at.call_args.kwargs["existing_only"], True)
        self.assertFalse(sites.RESULTS.exists())  # 网页没了，不能怪网站

    def test_learned_sites_are_written_to_the_list(self):
        for page in "abc":
            sites.remember("ia", f"https://www.new.org/{page}", False, "空白")
            sites.remember("ia", f"https://good.org/{page}", False, "空白")
            sites.remember("at", f"https://old.org/{page}", False, "验证页")
        names = Path(sites.RESULTS).with_name("names.yml")
        names.write_text("# 说明\nold.org:\n  Internet Archive: 否\n  Archive Today: 可\n  说明:\n  - 登录\ngood.org:\n  Internet Archive: 可\n  Archive Today: 否\n  说明:\n  - 人工确认能存\n", encoding="utf-8")
        with patch.object(archive.footnote_mod, "UNAVAILABLE", names):
            self.assertEqual((len(sites.write()), sites.write()), (2, []))
            self.assertEqual(archive.footnote_mod.archive_policy("https://www.new.org/x"), ("否", "可"))
            self.assertEqual(archive.footnote_mod.archive_policy("https://other.new.org/x"), ("可", "可"))
            self.assertEqual(sites.stopped("ia", "https://good.org/x"), "")
            self.assertEqual(archive.footnote_mod.archive_policy("https://old.org/x"), ("否", "否"))

    def test_archive_sites_get_an_honest_agent(self):
        """Internet Archive 对假装浏览器的程序回 503。"""
        seen = []
        def answer(request, _timeout):
            seen.append(request.get_header("User-agent"))
            raise urllib.error.HTTPError(request.full_url, 404, "", None, None)
        with patch.object(download, "open_direct_first", side_effect=answer), \
                patch.object(download.ia_queue, "turn", side_effect=lambda _url: contextlib.nullcontext()):
            for url in ("https://web.archive.org/web/2id_/https://a.org/", "https://notarchive.org/"):
                with self.assertRaises(urllib.error.HTTPError):
                    download.fetch(url)
        self.assertEqual(seen, [download.ARCHIVE_UA, download.UA])

    def test_captcha_is_not_swallowed(self):
        with self.assertRaises(archive.CaptchaNeeded):
            self.run_process([], {NEW: BAD}, at=archive.CaptchaNeeded())

    def test_mac_window_only_when_asked(self):
        for window in (False, True):
            source = archive.Source(url=URL)
            refused = urllib.error.HTTPError(URL, 403, "", None, None)
            with (patch.object(archive, "fetch", side_effect=refused), patch.object(archive, "headless_fetch", return_value=b""),
                  patch.object(archive, "browser_fetch", return_value=b"") as browser, patch.object(archive, "log")):
                self.assertEqual(archive.download_original(source, window), window)
            self.assertEqual(browser.call_count, int(window))

    def test_firewall_page_is_not_the_original(self):
        page = '<html><script>var x = {appkey: "CF_APP_WAF", token: "a"}</script></html>'
        self.assertTrue(archive.looks_blocked(page.encode()))

    def test_old_failures_expire(self):
        with patch.object(sites.time, "time", return_value=0):
            for page in "ab":
                sites.remember("ia", f"https://example.org/{page}", False)
            self.assertTrue(sites.stopped("ia", URL))
        self.assertEqual(sites.stopped("ia", URL), "")

    def test_coolapk_feed_uses_the_readable_mirror(self):
        for url in ("https://www.coolapk.com/feed/36285885", "https://coolapk1s.com/feed/36285885?shareKey=x"):
            self.assertEqual(archive.site_rules.open_url(url), "https://www.coolapk1s.com/feed/36285885")
        self.assertEqual(archive.site_rules.open_url("https://www.coolapk.com/apk/1"), "https://www.coolapk.com/apk/1")

    def test_most_specific_entry_wins(self):
        with tempfile.TemporaryDirectory() as folder:
            names = Path(folder) / "names.yml"
            names.write_text("# 说明\nb.com:\n  Internet Archive: 可\n  Archive Today: 否\n  说明:\n  - 大站\nshow.b.com/platform:\n  Internet Archive: 否\n  Archive Today: 否\n  说明:\n  - 票务\nshow.b.com:\n  Internet Archive: 旧\n  Archive Today: 可\n", encoding="utf-8")
            with patch.object(archive.footnote_mod, "UNAVAILABLE", names):
                entry = archive.footnote_mod.policy_entry
                self.assertEqual(entry("https://www.b.com/x"), ("可", "否", "大站"))
                self.assertEqual(entry("https://show.b.com/platform/detail.html?id=1"), ("否", "否", "票务"))
                self.assertEqual(entry("https://show.b.com/platforms")[0], "旧")
                self.assertEqual(entry("https://ab.com/"), ("可", "可", ""))

    def test_second_old_snapshot(self):
        self.run_process([OLDER, OLD], {OLDER: BAD, OLD: OK})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()

    @staticmethod
    def fake_fetch(raw, failures):
        """failures：快照网址 → 前几次返回 503。"""
        left = {archive.ia_raw(url): times for url, times in failures.items()}

        def fetch(url, *_args, **_options):
            if left.get(url, 0) > 0:
                left[url] -= 1
                raise OSError("503")
            return raw[url].encode(), "text/html"
        return fetch

    def test_503_is_retried(self):
        self.run_process([OLD], {OLD: OK}, failures={OLD: 1})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()

    def test_all_old_unreachable_uses_oldest(self):
        self.run_process([OLDER, OLD], {OLDER: OK, OLD: OK}, failures={OLDER: 99, OLD: 99})
        self.assertEqual((self.source.ia, self.source.verdict.status), (OLDER, "unchecked"))
        self.save.assert_not_called()
        self.at.assert_not_called()

    def test_saved_elsewhere_and_unreachable_is_dropped(self):
        other = "https://web.archive.org/web/20261228000000/https://example.org/other"
        self.run_process([], {other: OK}, save=other, failures={other: 99})
        self.assertEqual((self.source.ia, self.source.verdict.status), ("", "incomplete"))

    def test_quotes_do_not_matter(self):
        self.assertEqual(archive.coverage("He said “it’s not available” today", "he said \"it's not available\" today"), 1.0)

    def test_gb_encoded_page(self):
        page = '<html><head><meta charset="gb2312"><title>昆仑万维</title></head><body>转让</body></html>'
        self.assertIn("昆仑万维", archive.decode_html(page.encode("gb18030")))

    def test_logo_footnote_is_not_reused(self):
        body = f"《[标志]({URL})》, 网站.（参照 2026-12-28）"
        choose = archive.footnote_mod.choose_label
        self.assertFalse(choose(URL, {"logo": body})[1])
        self.assertFalse(choose(URL, {"logo-white": body})[1])
        self.assertEqual(choose(URL, {"logout": body}), ("logout", True))

    @staticmethod
    def video_page(title, author, others):
        return (f'<html><head><title>{title}_哔哩哔哩_bilibili</title><meta name="description" content="简介, 视频播放量 1、'
                f'弹幕量 2, 视频作者 {author}, 作者简介 ，相关视频：{others}"></head><body><p>{others * 20}</p>'
                '<script>{"uploadDate":"2021-08-13T19:09:45.000Z"}</script></body></html>').encode()

    def test_bilibili_compares_the_video_not_recommendations(self):
        now = self.video_page("华为拆解", "波哥", "推荐视频甲，每次打开都不一样。")
        saved = self.video_page("华为拆解", "波哥", "推荐视频乙，和上面完全不同。")
        self.assertEqual(archive.verify(now, saved, "text/html", MagicMock()).status, "ok")
        other = self.video_page("别的视频", "波哥", "推荐视频甲，每次打开都不一样。")
        self.assertEqual(archive.verify(now, other, "text/html", MagicMock()).status, "incomplete")

    def guess(self, url, body):
        source = archive.Source(url, "", "", "", "")
        source.body, source.content_type = body, "text/html"
        archive.guess_metadata(source, None)
        return source.author, source.site, source.date

    def test_bilibili_metadata(self):
        self.assertEqual(self.guess("https://www.bilibili.com/video/BV1/", self.video_page("华为拆解", "波哥", "其它视频")),
                         ("波哥", "哔哩哔哩", "2021-08-14"))

    def test_greatfire_uses_last_test_date(self):
        page = b"""<html><head><title>Is x blocked?</title><meta name="description" content="100% blocked (last tested 2026-10-05).">
            </head><body><p>GreatFire has recorded interference since 2015-06-27.</p></body></html>"""
        self.assertEqual(self.guess("https://en.greatfire.org/https/x", page), ("", "GreatFire", "2026-10-05"))

    def reuse_footnote(self, body):
        link = {"title": "Internet Archive", "linkMode": "linked_url", "url": OLD}
        module = archive.footnote_mod
        with (redirect_stderr(io.StringIO()), patch.object(module, "fetch", return_value=({"url": URL}, {}, [link])),
              patch.object(module, "existing_footnotes", return_value={"abc": body})):
            return module.footnote("KEY", [], None)

    def test_existing_footnote_gets_missing_archive_link(self):
        body = f"《[标题]({URL})》, 网站.（参照 2026-12-23）"
        self.assertEqual(self.reuse_footnote(body), f"[^abc]: 《[标题]({URL})》, 网站.（参照 2026-12-23, [Internet Archive]({OLD})）")
        done = f"《[标题]({URL})》, 网站.（参照 2026-12-23, [Internet Archive]({OLDER})）"
        self.assertEqual(self.reuse_footnote(done), f"[^abc]: {done}")

    def test_at_error_page_is_rejected(self):
        page = "错误号: 412 自动验证失败，请重新刷新页面 由于触发哔哩哔哩安全风控策略，该次访问请求被拒绝。"
        with self.assertRaises(RuntimeError):
            archive_today.check_at_content("", page)
        text = "这是一段足够长的正文，用来核对快照。" * 4
        self.assertEqual(archive_today.check_at_content(text, "网页存档 " + text), "")
        self.assertIn("0%", archive_today.check_at_content(text, "另一篇完全不同的文章，什么也对不上。" * 5))

    def open_zotero(self, *ready, code=0):
        module = archive.footnote_mod
        with (redirect_stderr(io.StringIO()), patch.object(module, "zotero_ready", side_effect=[*ready]),
              patch.object(module.sys, "platform", "darwin"), patch.object(module.time, "sleep"),
              patch.object(module.subprocess, "run", return_value=MagicMock(returncode=code)) as run):
            module.open_zotero()
        return run

    def test_zotero_already_open(self):
        self.open_zotero(True).assert_not_called()

    def test_zotero_is_opened_and_waited_for(self):
        self.open_zotero(False, False, False, True).assert_called_once_with(["open", "-g", "-a", "Zotero"], capture_output=True)

    def test_zotero_missing(self):
        with self.assertRaises(SystemExit):
            self.open_zotero(False, code=1)

    def test_zotero_refuses_scripts(self):
        module = archive.footnote_mod
        refused = urllib.error.HTTPError("u", 403, "no", None, None)
        with patch.object(module.OPENER, "open", side_effect=refused), self.assertRaises(SystemExit):
            module.zotero_ready()

    def test_excluded_site_skips_saving(self):
        page = io.BytesIO(gzip.compress(b"This URL has been excluded from the Wayback Machine."))
        blocked = [urllib.error.HTTPError("u", 403, "no", None, body) for body in (io.BytesIO(b""), page)]
        with redirect_stderr(io.StringIO()), patch.object(internet_archive, "fetch", side_effect=blocked), \
             self.assertRaises(archive.ExcludedFromWayback):
            archive.ia_existing(URL)
        self.run_process(archive.ExcludedFromWayback(), {})
        self.assertEqual(self.source.ia, "")
        self.save.assert_not_called()
        self.at.assert_called_once()

    def test_telegram_uses_the_linked_message(self):
        item = '<a class="tgme_widget_message_date" href="https://t.me/fan/{}"><time datetime="{}" class="time"></time></a>'
        page = "<html><body>" + item.format(1181, "2020-12-28T10:00:00+00:00") + item.format(1191, "2021-01-13T23:56:09+00:00")
        self.assertEqual(self.guess("https://t.me/s/fan/1191", page.encode())[2], "2021-01-14")

    def test_site_and_author_guesses(self):
        self.assertTrue(archive.guessed_from_domain("Theregister", "https://www.theregister.com/x", "The Register"))
        self.assertFalse(archive.guessed_from_domain("Wired", "https://www.wired.com/x", "<p>Wired</p>"))
        self.assertTrue(archive.is_site_itself("BusinessToday In", "Business Today", "https://www.businesstoday.in/x"))
        self.assertFalse(archive.is_site_itself("Richard Speed", "The Register", "https://www.theregister.com/x"))
        self.assertFalse(archive.is_site_itself("", "", "https://example.org"))

    def test_licence_number_and_home_page_have_no_date(self):
        footer = "<p>粤B2-20180425</p>"
        self.assertFalse(archive.date_in_page("2018-04-25", "https://example.org/a", footer))
        self.assertTrue(archive.date_in_page("2018-04-25", "https://example.org/a", footer + "<p>2018-04-25 发布</p>"))
        page = '<html><head><title>酷安</title><meta property="article:published_time" content="2018-04-25"></head><body>x</body></html>'
        self.assertEqual(self.guess("https://www.coolapk.com/", page.encode())[2], "")
        self.assertEqual(self.guess("https://www.coolapk.com/a", page.encode())[2], "2018-04-25")

    def test_saved_but_unreachable_is_kept(self):
        self.run_process([], {NEW: OK}, failures={NEW: 99})
        self.assertEqual((self.source.ia, self.source.verdict.status), (NEW, "unchecked"))
        self.at.assert_not_called()

    def test_text_after_stray_html_end_tag(self):
        text = "为了加强和保障国家情报工作，维护国家安全和利益，根据宪法，制定本法。"
        page = f"<html><body><ul><li>首页</li></ul></html><div><p>{text}</p><p>{text}</p></div></body></html>"
        self.assertIn(text, archive.page_text(page.encode()))

    def test_oldest_first(self):
        self.run_process([OLDER, OLD], {OLDER: OK, OLD: OK})
        self.assertEqual(self.source.ia, OLDER)

    def test_newest_is_tried_after_three_oldest(self):
        bad = [f"https://web.archive.org/web/2023010{n}000000/{URL}" for n in range(1, 6)]
        self.run_process([*bad, OLD], {**dict.fromkeys(bad, BAD), OLD: OK})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()

    def test_none_saves_new(self):
        self.run_process([], {NEW: OK})
        self.assertEqual(self.source.ia, NEW)
        self.save.assert_called_once()

    def test_mismatched_old_saves_new_and_warns(self):
        self.run_process([OLD], {OLD: BAD, NEW: OK})
        self.assertEqual(self.source.ia, NEW)
        self.assertTrue(any(OLD in note for note in self.source.notes))

    def test_uncertain_old_is_only_a_fallback(self):
        self.run_process([OLD], {OLD: UNSURE, NEW: OK})
        self.assertEqual(self.source.ia, NEW)
        self.run_process([OLD], {OLD: UNSURE}, save=RuntimeError("存不了"))
        self.assertEqual(self.source.ia, OLD)

    def test_nothing_usable_goes_to_archive_today(self):
        self.run_process([OLD], {OLD: BAD}, save=RuntimeError("存不了"))
        self.assertEqual(self.source.ia, "")
        self.at.assert_called_once()

    def test_snapshot_older_than_the_cited_day_is_not_reused(self):
        self.run_process([OLDER, OLD], {OLDER: OK, OLD: OK}, since="2024-06")
        self.assertEqual(self.source.ia, OLD)  # 有够新的就沿用
        self.save.assert_not_called()
        self.run_process([OLDER, OLD], {OLDER: OK, OLD: OK, NEW: OK}, since="2026-12-23")
        self.assertEqual(self.source.ia, NEW)
        self.assertTrue(any("早于 2026-12-23" in note and OLD in note for note in self.source.notes))
        self.run_process([OLD], {OLD: OK}, save=RuntimeError("存不了"), at=RuntimeError("也存不了"), since="2026-12-23")
        self.assertEqual((self.source.ia, self.source.at), ("", None))  # 宁可说没有存成
        self.assertEqual(self.at.call_args.kwargs["since"], "2026-12-23")

    def test_older_snapshot_of_a_vanished_page_needs_a_look(self):
        def gone(source, _window=False):
            source.body, source.dead = None, True
            return True
        with patch.object(type(self), "download", staticmethod(gone)):
            self.run_process([OLDER, OLD], {OLDER: OK, OLD: OK}, at=RuntimeError("没有找到旧快照"), since="2026-12-23")
        self.assertEqual(self.source.ia, OLD)  # 离所引的日子最近的一份
        self.assertIn("需要人工看一下", self.source.verdict.reason)
        self.save.assert_not_called()

    def test_cited_day_is_read_from_the_page(self):
        page = '<html><head><title>题</title><meta property="article:published_time" content="2026-04-25"></head><body>x</body></html>'
        source = archive.Source(URL, body=page.encode(), content_type="text/html")
        self.assertEqual((archive.cited_day(source), source.title, source.notes), ("2026-04-25", "", []))
        source.since = "2026-12-23"
        self.assertEqual(archive.cited_day(source), "2026-12-23")

    def test_too_early(self):
        for link, since, expected in ((OLD, "2025-01-03", True), (OLD, "2025-01-02", False), (OLD, "2025", False), (OLD, "2025-02", True),
                                      (OLD, "", False), (f"https://archive.today/2024.12.30-010203/{URL}", "2025-01-01", True),
                                      ("https://archive.md/AbCdE", "2025-01-01", False)):
            self.assertEqual(judge.too_early(link, since), expected, (link, since))

    def test_only_this_run_is_reported(self):
        self.assertEqual(archive.saved_links(archive.Source(URL)), "")
        source = archive.Source(URL, ia=OLD, at=(f"https://archive.today/2024.12.30-010203/{URL}", "https://archive.today/AbCdE"))
        self.assertEqual(archive.saved_links(source), f"[Internet Archive]({OLD}), [Archive Today]({source.at[0]} \"{source.at[1]}\")")

    def test_fresh_skips_old(self):
        self.run_process([OLD], {OLD: OK, NEW: OK}, fresh=True)
        self.assertEqual(self.source.ia, NEW)


if __name__ == "__main__":
    unittest.main()
