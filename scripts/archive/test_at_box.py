# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18"]
# ///
"""离线运行：uv run scripts/archive/test_at_box.py"""
import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import archive_today as archive
import batch
import box
import machine_lock

URL = "https://example.org/news/1"
TEXT = "这是一段用来核对的正文，写了活动时间和处理结果。" * 8
HOME = "https://archive.ph/"


def saved(code="AbCdE", day="2026.12.28-080000", url=URL, text=TEXT):
    return f'''<html><body><div id="HEADER"><input value="{url}"></div>
<input id="SHARE_SHORTLINK" value="{HOME}{code}"><input id="SHARE_LONGLINK" value="{HOME}{day}/{url}">
<div id="CONTENT"><script>var hidden = 1</script><p>{text}</p></div></body></html>'''


OLD = saved("OldOn", "2023.01.02-030405", text="完全不同的旧内容，讲的是另外一件事情。" * 8)
OLD_LINK = f"https://archive.today/2023.01.02-030405/{URL}"


class FakeTab:
    """每次打开网页，依次停在一组 (网址, 标题, 网页)；同一状态会连续出现几次。"""

    def __init__(self, *visits):
        self.visits, self.opened, self.kept, self.reads, self.now = list(visits), [], 0, 0, []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        pass

    def open(self, url):
        self.opened.append(url)
        self.now = [step for step in self.visits.pop(0) for _ in range(4)]

    def keep(self):
        self.kept += 1

    def state(self):
        if len(self.now) > 1:
            self.page = self.now.pop(0)
        if isinstance(self.page, Exception):
            raise self.page
        return False, self.page[0], self.page[1]

    def html(self):
        self.reads += 1
        return self.page[2]


class ArchiveToday(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.stall = self.enterContext(patch.object(archive.sites, "STALL", folder / "a/stalled.json"))  # 不碰真实的记录

    def test_lock_lets_three_in(self):
        """锁按文件算，所以在同一进程里绕开嵌套计数也能测。"""
        with tempfile.TemporaryDirectory() as folder, patch.object(machine_lock, "LOCK_FOLDER", Path(folder)), \
                contextlib.redirect_stderr(None), contextlib.ExitStack() as held:
            def take():
                machine_lock._held.clear()
                return machine_lock.machine_lock("archive-today", wait=0, slots=3)
            for _ in range(3):
                held.enter_context(take())
            with self.assertRaises(TimeoutError):
                held.enter_context(take())

    tries = 1

    def save(self, *visits, original=TEXT, mementos=None, **options):
        if mementos is None:  # 一上来就在存新的，说明以前没有
            mementos = () if "/wip/" in visits[0][0][0] else ("https://archive.md/2023/x",)
        self.tab, self.notes = FakeTab(*visits), []
        with (patch.object(archive, "BoxTab", return_value=self.tab) as self.box, patch.object(archive.time, "sleep"),
              patch.object(archive, "log"), patch.object(archive, "at_mementos", return_value=list(mementos)),
              patch.object(archive.sites, "at_plan", return_value=(self.tries, "")), patch.object(archive.sites, "remember") as self.remember):
            return archive.at_save(URL, original, self.notes, **options)

    def test_new_snapshot_is_read_once(self):
        links = self.save([(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved())])
        self.assertEqual(links, (f"https://archive.today/2026.12.28-080000/{URL}", "https://archive.today/AbCdE"))
        self.assertEqual((self.tab.kept, self.tab.reads, self.notes), (0, 1, []))
        self.remember.assert_called_once_with("at", URL, True, "")

    def test_captcha_stops_at_once_and_is_not_a_failure(self):
        with self.assertRaisesRegex(archive.CaptchaNeeded, "127.0.0.1:6080"):
            self.save([(HOME + "submit/?url=x", "archive.ph", "验证页")])
        self.assertEqual(self.tab.kept, 1)
        self.remember.assert_not_called()

    def wait(self, *lists):
        """依次给出浏览器的标签页列表，返回翻到前面的标签页和打印的话。"""
        lists, shown, err = list(lists), [], io.StringIO()

        def docker(*args):
            path = args[-1].partition("/json/")[2]
            if path == "list":
                return json.dumps([{"id": str(n), "type": "page", "url": url, "title": title}
                                   for n, (url, title) in enumerate(lists.pop(0))])
            shown.append(path)
        with patch.object(box, "BoxTab", return_value=FakeTab([(HOME, "", "")])) as tab, patch.object(box, "docker", docker), \
                patch.object(FakeTab, "state"), patch.object(box.time, "sleep"), contextlib.redirect_stderr(err):
            box.wait()
        tab.assert_called_once_with(queue=False)  # 等的时候不占存档的名额
        self.assertEqual(lists, [])
        return shown, err.getvalue()

    def test_wait_ends_when_lia_passes(self):
        page, stuck = ("https://example.org/", "别的"), (HOME + "submit/?url=x", "archive.ph")
        shown, said = self.wait([page, stuck], [page, stuck], [page], [stuck], [page], [page], [page])
        self.assertEqual(shown, ["activate/1", "activate/1", "activate/0"])
        self.assertEqual(said.count(box.SCREEN), 1)

    def test_wait_returns_when_no_captcha_is_open(self):
        saving = (HOME + "wip/AbCdE", "archive.ph")
        self.assertEqual(self.wait([saving], [saving], [("about:blank", "")]), ([], ""))

    def test_sweep_closes_only_what_captchas_left_behind(self):
        """通过验证后没有脚本管的才关；在用的、还停在验证页的、正在存的和浏览器自带的空白页都留着。"""
        page = lambda key, url, title, attached=False, kind="page": {"targetId": key, "url": url, "title": title, "attached": attached, "type": kind}
        targets, closed = [page("left", HOME + "AbCdE", "一篇新闻"), page("other", "https://archive.li/BbCdE", "archive.li/BbCdE"),
                           page("busy", HOME + "CbCdE", "正在读", attached=True), page("captcha", HOME + "submit/?url=x", "archive.ph"),
                           page("saving", HOME + "wip/DbCdE", ""), page("blank", "about:blank", "about:blank"),
                           page("site", "https://example.org/", "别的网站"), page("worker", HOME + "sw.js", "", kind="service_worker")], []

        def docker(*args):
            if box.TARGETS in args:
                return json.dumps(targets)
            closed.append(args[-1].partition("/json/")[2])
            if len(closed) == 1:
                raise box.BoxError("别的脚本先关掉了")
        with patch.object(box, "docker", docker):
            box.sweep()
        self.assertEqual(closed, ["close/left", "close/other"])

    def test_tab_sweeps_on_the_way_out(self):
        tab = box.BoxTab(queue=False)
        tab._process = MagicMock()
        for trouble in (None, box.BoxError("没有响应")):  # 清理出错不影响存档
            with patch.object(box, "sweep", side_effect=trouble) as sweep:
                tab.__exit__(None, None, None)
            sweep.assert_called_once_with()
        self.assertEqual(tab._process.communicate.call_count, 2)

    def test_batch_waits_again_when_another_captcha_comes_up(self):
        def run(command, stdout, **_options):
            if "https://a.org/" in command and call.call_count < 4:  # 前两轮都要验证
                return subprocess.CompletedProcess([], 3)
            stdout.write("[^x]: 脚注\n")
            return subprocess.CompletedProcess([], 0)
        with tempfile.TemporaryDirectory() as folder, patch.object(batch.subprocess, "run", side_effect=run) as call, \
                patch.object(box, "wait") as wait, patch.object(batch.channel_queue, "every", return_value=[]), \
                patch.object(batch.sys, "argv", ["batch.py", "--wait", "docs/x.md", folder, "a=https://a.org/", "b=https://b.org/"]), \
                contextlib.redirect_stdout(None):
            batch.main()
        self.assertEqual((wait.call_count, call.call_count), (3, 4))  # b 只存一次

    def test_batch_leaves_captcha_items_for_the_rerun(self):
        """要验证的来源不能留下脚注，否则重跑时会被跳过，永远少一份存档。"""
        codes = {"a": 3, "b": 0}
        def run(command, stdout, **_options):
            key = "a" if "https://a.org/" in command else "b"
            if not codes[key]:
                stdout.write(f"[^{key}]: 脚注\n")
            return subprocess.CompletedProcess([], codes[key])
        with tempfile.TemporaryDirectory() as folder, patch.object(batch.subprocess, "run", side_effect=run) as call, \
                patch.object(box, "wait") as wait, contextlib.redirect_stdout(None):
            jobs = ["docs/x.md", folder, "a=https://a.org/", "b=https://b.org/"]
            with patch.object(batch.sys, "argv", ["batch.py", *jobs]), self.assertRaises(SystemExit) as stop:
                batch.main()
            self.assertEqual((stop.exception.code, call.call_count), (3, 2))
            codes["a"] = 0
            with patch.object(batch.sys, "argv", ["batch.py", "--wait", *jobs]):
                batch.main()
            self.assertEqual((wait.call_count, call.call_count), (1, 3))  # 只重跑没存的那条

    def test_mementos_come_from_the_timemap(self):
        listing = (f'<{URL}>; rel="original",\n<http://archive.md/timegate/{URL}>; rel="timegate",\n'
                   f'<http://archive.md/20230102030405/{URL}>; rel="first memento"; datetime="x",\n'
                   f'<http://archive.md/20240102030405/{URL}>; rel="last memento"; datetime="x"')
        with patch.object(archive, "fetch", return_value=(listing.encode(), "")):
            self.assertEqual(archive.at_mementos(URL), [f"https://archive.md/{y}0102030405/{URL}" for y in (2023, 2024)])
        missing = archive.urllib.error.HTTPError(URL, 404, "", None, None)
        with patch.object(archive, "fetch", side_effect=missing):
            self.assertEqual(archive.at_mementos(URL), [])

    def test_matching_old_snapshot_is_reused(self):
        self.save([(HOME + "OldOn", "新闻", saved("OldOn", "2023.01.02-030405"))])
        self.assertEqual((len(self.tab.opened), self.notes), (1, []))

    def test_different_old_snapshot_is_saved_again(self):
        links = self.save([(HOME + "OldOn", "新闻", OLD)], [(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved())])
        self.assertEqual(links[1], "https://archive.today/AbCdE")
        self.assertTrue(self.tab.opened[1].endswith("&anyway=1"))
        self.assertIn(OLD_LINK, self.notes[0])

    def test_old_snapshot_from_before_the_cited_day(self):
        listed = ["http://archive.md/20230102030405/" + URL]
        links = self.save([(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved())], mementos=listed, since="2026-12-23")
        self.assertEqual(links[1], "https://archive.today/AbCdE")
        self.assertTrue(self.tab.opened[0].endswith("&anyway=1"))  # 旧的不打开，直接存新的
        with self.assertRaisesRegex(RuntimeError, "只有早于 2026-12-23"):  # 给回来的还是旧的
            self.save([(HOME + "OldOn", "新闻", OLD)], mementos=listed, since="2026-12-23")
        links = self.save([(HOME + "OldOn", "新闻", OLD)], mementos=listed, since="2026-12-23", original="", existing_only=True)
        self.assertEqual(links[0], OLD_LINK)  # 原网页没了，只有这份
        self.assertTrue(any("需要人工看一下" in note for note in self.notes))

    def test_submission_that_only_says_loading(self):
        """archive.today 不收新的时，早点放弃；停一阵不提交，旧快照照样找，越久没好停得越久。"""
        page = [(HOME + "submit/?url=x", "", '<html><body><div><img src="//archive.li/loading.gif"> <span>Loading</span><hr></div></body></html>')]
        for hours in (1, 4, 24, 24):
            with self.assertRaisesRegex(RuntimeError, "不收新的"):
                self.save(page, mementos=())
            left = json.loads(self.stall.read_text(encoding="utf-8"))
            self.assertAlmostEqual(left["until"] - archive.time.time(), hours * 3600, delta=60)
            for fresh in (False, True):
                with self.assertRaisesRegex(RuntimeError, "不收新的"):
                    self.save(mementos=(), fresh=fresh)
                self.box.assert_not_called()  # 停着的时候不再打开提交页，也就遇不到验证
            self.assertEqual(self.save([(HOME + "OldOn", "新闻", saved("OldOn", "2023.01.02-030405"))])[1], "https://archive.today/OldOn")
            self.stall.write_text(json.dumps(left | {"until": 0}), encoding="utf-8")
        self.save([(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved())])
        self.assertFalse(self.stall.exists())  # 存成一次就重新算

    def test_fresh_saves_again_even_when_matching(self):
        self.save([(HOME + "OldOn", "新闻", saved("OldOn", "2023.01.02-030405"))], [(HOME + "AbCdE", "新闻", saved())], fresh=True)
        self.assertEqual(len(self.tab.opened), 2)

    def test_saving_again_must_give_a_new_snapshot(self):
        again = [(HOME + "OldOn", "新闻", OLD)], [(HOME + "OldOn", "新闻", OLD)]
        self.assertEqual(self.save(*again)[1], "https://archive.today/OldOn")
        self.assertIn("没有存成新快照", self.notes[-1])
        with self.assertRaisesRegex(RuntimeError, "没有存成新快照"):
            self.save(*again, fresh=True)

    def test_gone_page_only_looks_for_old_snapshots(self):
        self.save([(f"{HOME}20230102030405/{URL}", "新闻", OLD)], original="", existing_only=True)
        self.assertEqual(self.tab.opened, [f"{HOME}2023/x"])
        self.assertIn("2023.01.02", self.notes[0])
        with self.assertRaisesRegex(RuntimeError, "没有找到旧快照"):
            self.save([(f"{HOME}newest/{URL}", "没有结果", "")], original="", existing_only=True)
        with self.assertRaisesRegex(RuntimeError, "没有找到旧快照"):
            self.save(original="", existing_only=True, mementos=())
        self.box.assert_not_called()  # 查到没有就不启动虚拟屏幕

    def test_previous_page_is_not_taken(self):
        with self.assertRaisesRegex(RuntimeError, "对不上"):
            self.save([(HOME + "AbCdE", "新闻", OLD)], mementos=())

    def test_rejects_other_pages_and_error_pages(self):
        with self.assertRaises(archive.ArchiveMismatch):
            self.save([(HOME + "AbCdE", "新闻", saved(url="https://example.org/other"))])
        with self.assertRaisesRegex(RuntimeError, "验证页或错误页"):
            self.save([(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved(text="Access denied"))])
        self.assertIs(self.remember.call_args.args[2], False)

    def blocked(self, code, url=URL, title="Weixin Official Accounts Platform", text="环境异常"):
        html = saved(code, f"2026.12.28-08000{code[-1]}", url=url, text=text).replace("<html>", f"<html><head><title>{title}</title></head>")
        return [(HOME + "wip/" + code, "", ""), (HOME + code, title, html)]

    def test_blocked_copy_is_saved_again_under_another_address(self):
        self.tries = 3
        captcha = "https://example.org/captcha?target=x"  # 微信会跳到验证码网址
        links = self.save(self.blocked("AbCd1", captcha), self.blocked("AbCd2", captcha), self.blocked("AbCd3", archive.variant(URL, 3), "文章", TEXT))
        self.assertEqual(links[1], "https://archive.today/AbCd3")
        self.assertEqual(["_r%3D" in u for u in self.tab.opened], [False, True, True])
        self.remember.assert_called_once_with("at", URL, True, "")
        with self.assertRaisesRegex(RuntimeError, "验证页或错误页"):
            self.save(*(self.blocked(f"AbCd{i}") for i in range(1, 5)))
        self.assertEqual(len(self.tab.opened), 3)
        self.assertIs(self.remember.call_args.args[2], False)

    def test_other_pages_are_only_looked_up_before_saving(self):
        def run(*visits, mementos=("x",)):
            self.tab, plans = FakeTab(*visits), [None, (1, "")]
            with (patch.object(archive, "BoxTab", return_value=self.tab), patch.object(archive.time, "sleep"), patch.object(archive, "log"),
                  patch.object(archive, "at_mementos", return_value=list(mementos)), patch.object(archive, "survey") as survey,
                  patch.object(archive.sites, "at_plan", side_effect=lambda _: plans.pop(0)), patch.object(archive.sites, "remember")):
                archive.at_save(URL, TEXT, [])
            return survey.call_count
        good = [(HOME + "OldOn", "新闻", saved("OldOn"))]
        self.assertEqual(run(good), 0)
        new = [(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved())]
        self.assertEqual(run([(HOME + "OldOn", "新闻", OLD)], new), 1)
        self.assertEqual(run(new, mementos=()), 1)

    def test_empty_address_falls_back_to_the_old_copy(self):
        empty = [(HOME + "AbCdE", "", "<html><body><h1>Not Found (yet?)</h1></body></html>")]
        links = self.save([(HOME + "OldOn", "新闻", OLD)], [(HOME + "wip/AbCdE", "", ""), *empty], *[empty] * 4)
        self.assertEqual(links[1], "https://archive.today/OldOn")
        self.assertIn(HOME + "AbCdE", self.notes[-1])
        links = self.save([(HOME + "wip/AbCdE", "", ""), *empty], [(HOME + "AbCdE", "新闻", saved())], mementos=())
        self.assertEqual(links[1], "https://archive.today/AbCdE")  # 晚一点才出来

    def test_older_copy_is_used_when_the_newest_is_an_empty_shell(self):
        shell = [(HOME + "NewOn", "", saved("NewOn", text="知乎，让每一次点击都充满意义 —— 欢迎来到知乎，发现问题背后的世界。\n0%\n10%"))]
        old = [(HOME + "OldOn", "新闻", saved("OldOn", "2024.01.02-030405"))]
        links = self.save(shell, old, original=TEXT * 9, mementos=("https://archive.md/1/x", "https://archive.md/3/x"))
        self.assertEqual(links[1], "https://archive.today/OldOn")
        self.assertEqual(self.tab.opened, [HOME + "3/x", HOME + "1/x"])
        self.assertEqual(self.notes, [])

    def test_copy_from_today_is_not_submitted_again(self):
        now = archive.dt.datetime.now(archive.dt.UTC).strftime("%Y.%m.%d-%H%M%S")
        links = self.save([(HOME + "NowOn", "新闻", saved("NowOn", now, text="完全不同的内容，讲的是另外一件事情。" * 9))])
        self.assertEqual((links[1], len(self.tab.opened), len(self.notes)), ("https://archive.today/NowOn", 1, 1))

    def test_rate_limited_lookup_reads_the_list_instead(self):
        busy = (b"<h1>Too Many Requests</h1>", "text/html")
        with (tempfile.TemporaryDirectory() as folder, patch.object(archive, "TIMEMAP_STOP", Path(folder) / "stop"), patch.object(archive.time, "sleep"),
              patch.object(archive, "fetch", side_effect=[busy, (b"", ""), busy, busy]) as fetch):
            self.assertEqual(archive.at_mementos(URL), [])  # 重试一次就好了
            for calls in (4, 4):  # 两次都不行就停一阵，停着时不再去问
                with self.assertRaisesRegex(OSError, "太频繁"):
                    archive.at_mementos(URL)
                self.assertEqual(fetch.call_count, calls)
        listing = "".join(f'<a href="{HOME}{code}">{text}</a>' for code, text in
                          (("OldOn", "18 May 2022 20:31"), ("NewOn", "code 403<br>29 Dec 2026 08:04"), ("OldOn", "标题"), ("HelpX", "说明")))
        self.assertEqual(archive.copies(listing), [HOME + "OldOn"])
        self.tab = FakeTab([(HOME + URL, "列表", listing)], [(HOME + "OldOn", "新闻", saved("OldOn"))])
        with (patch.object(archive, "BoxTab", return_value=self.tab), patch.object(archive.time, "sleep"), patch.object(archive, "log"),
              patch.object(archive, "at_mementos", side_effect=OSError("太频繁")), patch.object(archive.sites, "at_plan", return_value=(0, "停手"))):
            self.assertEqual(archive.at_save(URL, TEXT, [])[1], "https://archive.today/OldOn")

    def test_error_code_in_the_site_list_counts_as_blocked(self):
        html = (f'<html><body><div id="row0"><a href="{HOME}Ab001"><div>code 403</div><div>28 Dec 2026 07:13</div></a>'
                f'<a href="{HOME}Ab001">问题 - 知乎</a><a href="{HOME}https://a.org/1">https://a.org/1</a></div></body></html>')
        self.assertEqual(archive.tally(archive.listed(html), archive.dt.date(2026, 12, 29))["bad"], 1)

    def test_hopeless_site_is_not_submitted(self):
        self.tries = 0
        with self.assertRaises(RuntimeError):
            self.save(mementos=())
        self.box.assert_not_called()
        self.assertEqual(self.save([(HOME + "OldOn", "新闻", saved("OldOn"))])[1], "https://archive.today/OldOn")
        self.assertIn("/2023/x", self.tab.opened[0])

    def test_listing_is_counted(self):
        def row(n, title, page, day="28 Dec 2026"):
            return (f'<div id="row{n}"><a href="{HOME}Ab{n:03}"><div>{day} 07:13</div></a><a href="{HOME}Ab{n:03}">{title}</a>'
                    f'<a href="{HOME}{page}">{page}</a></div>')
        html = "<html><body>" + "".join([
            row(0, "Weixin Official Accounts Platform", "https://a.org/1"), row(1, "一篇文章", "https://a.org/2"),
            row(2, "另一篇", "https://a.org/mp/captcha?x"), row(3, "", "https://a.org/3"), row(4, "旧文章", "https://a.org/4", "1 Jan 2024"),
            *(row(n, "首页", f"https://a.org/{n}") for n in (5, 6, 7))]) + "</body></html>"
        self.assertEqual(archive.tally(archive.listed(html), archive.dt.date(2026, 12, 29)), {"good": 1, "bad": 2, "unsure": 3})

    def test_plan_uses_local_records_first(self):
        real = archive.sites
        with tempfile.TemporaryDirectory() as folder, patch.object(real, "RESULTS", Path(folder) / "r.jsonl"):
            self.assertIsNone(real.at_plan(URL))
            for good, bad, unsure, tries in ((9, 0, 0, 1), (11, 9, 0, 3), (1, 1, 0, 4), (0, 10, 0, 0), (0, 3, 0, 4), (0, 0, 9, 4), (0, 0, 0, 1)):
                real.remember_survey(URL, {"good": good, "bad": bad, "unsure": unsure})
                self.assertEqual(real.at_plan(URL)[0], tries, (good, bad, unsure))
            for page in "ab":
                real.remember("at", f"https://example.org/{page}", False, "验证页")
            self.assertEqual(real.at_plan(URL)[0], 0)

    def test_long_title_about_captchas_is_an_article(self):
        self.assertFalse(archive.blocked_title("多地居民反映收不到短信验证码，运营商回应称系统正在升级维护中"))
        self.assertTrue(archive.blocked_title("百度安全验证"))

    def test_old_snapshot_is_kept_when_the_new_one_is_blocked(self):
        links = self.save([(HOME + "OldOn", "新闻", OLD)], [(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved(text="请稍候"))])
        self.assertEqual(links[1], "https://archive.today/OldOn")
        self.assertIn("沿用旧快照", self.notes[-1])

    def test_page_text_leaves_out_scripts(self):
        self.assertNotIn("hidden", archive.at_page(saved())["text"])

    def test_never_touches_mac_windows(self):
        """存 archive.today 不能控制 Mac 上的浏览器，那样会抢走前台、打断输入法。"""
        for name in ("archive.py", "archive_today.py", "box.py", "box/tab.py"):
            text = (Path(archive.__file__).parent / name).read_text(encoding="utf-8")
            self.assertNotIn("Application(", text)
            self.assertNotIn("Google Chrome.app", text)


if __name__ == "__main__":
    unittest.main()
