# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0"]
# ///
"""离线运行：uv run scripts/archive/test_at_box.py"""
import contextlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import archive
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

    def save(self, *visits, original=TEXT, mementos=("https://archive.md/2023/x",), **options):
        self.tab, self.notes = FakeTab(*visits), []
        with (patch.object(archive, "BoxTab", return_value=self.tab) as self.box, patch.object(archive.time, "sleep"),
              patch.object(archive, "log"), patch.object(archive, "at_mementos", return_value=list(mementos)),
              patch.object(archive.sites, "remember") as self.remember):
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

    def test_wait_ends_when_lia_passes(self):
        class Tab(FakeTab):
            alone = FakeTab.keep
        tab = Tab([(HOME + "newest/x", "archive.ph", ""), (HOME + "20260101/x", "Wikipedia", "")])
        with patch.object(box, "BoxTab", return_value=tab), patch.object(box.time, "sleep"), contextlib.redirect_stderr(None):
            box.wait()
        self.assertEqual(tab.kept, 1)
        self.assertFalse(box.is_captcha(HOME + "wip/AbCdE", "archive.ph"))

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

    def test_fresh_saves_again_even_when_matching(self):
        self.save([(HOME + "OldOn", "新闻", saved("OldOn", "2023.01.02-030405"))], [(HOME + "AbCdE", "新闻", saved())], fresh=True)
        self.assertEqual(len(self.tab.opened), 2)

    def test_saving_again_must_give_a_new_snapshot(self):
        with self.assertRaisesRegex(RuntimeError, "没有存成新快照"):
            self.save([(HOME + "OldOn", "新闻", OLD)], [(HOME + "OldOn", "新闻", OLD)])

    def test_gone_page_only_looks_for_old_snapshots(self):
        self.save([(f"{HOME}20230102030405/{URL}", "新闻", OLD)], original="", existing_only=True)
        self.assertEqual(self.tab.opened, [f"{HOME}newest/{URL}"])
        self.assertIn("2023.01.02", self.notes[0])
        with self.assertRaisesRegex(RuntimeError, "没有找到旧快照"):
            self.save([(f"{HOME}newest/{URL}", "没有结果", "")], original="", existing_only=True)
        with self.assertRaisesRegex(RuntimeError, "没有找到旧快照"):
            self.save(original="", existing_only=True, mementos=())
        self.box.assert_not_called()  # 查到没有就不启动虚拟屏幕

    def test_previous_page_is_not_taken(self):
        with self.assertRaisesRegex(RuntimeError, "对不上"):
            self.save([(HOME + "AbCdE", "新闻", OLD)])

    def test_rejects_other_pages_and_error_pages(self):
        with self.assertRaises(archive.ArchiveMismatch):
            self.save([(HOME + "AbCdE", "新闻", saved(url="https://example.org/other"))])
        with self.assertRaisesRegex(RuntimeError, "验证页或错误页"):
            self.save([(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved(text="Access denied"))])
        self.assertIs(self.remember.call_args.args[2], False)

    def test_wechat_block_page_is_saved_again(self):
        """微信随机拦 archive.today：看标题认出验证页，最多存三次，存成了不记作失败。"""
        wechat = "https://mp.weixin.qq.com/s/abc"
        def visit(code, blocked):
            html = saved(code, f"2026.12.28-08000{code[-1]}", url=wechat, text="环境异常" if blocked else TEXT)
            title = "Weixin Official Accounts Platform" if blocked else "文章"
            return [(HOME + "wip/" + code, "", ""), (HOME + code, title, html.replace("<html>", f"<html><head><title>{title}</title></head>"))]
        with patch(f"{__name__}.URL", wechat):
            self.assertEqual(self.save(visit("AbCd1", True), visit("AbCd2", True), visit("AbCd3", False))[1], "https://archive.today/AbCd3")
            self.remember.assert_called_once_with("at", wechat, True, "")
            with self.assertRaisesRegex(RuntimeError, "微信的验证页"):
                self.save(*(visit(f"AbCd{i}", True) for i in range(1, 5)))
        self.assertEqual(len(self.tab.opened), 3)

    def test_old_snapshot_is_kept_when_the_new_one_is_blocked(self):
        links = self.save([(HOME + "OldOn", "新闻", OLD)], [(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved(text="请稍候"))])
        self.assertEqual(links[1], "https://archive.today/OldOn")
        self.assertIn("沿用那份旧快照", self.notes[-1])

    def test_page_text_leaves_out_scripts(self):
        self.assertNotIn("hidden", archive.at_page(saved())["text"])

    def test_never_touches_mac_windows(self):
        """存 archive.today 不能控制 Mac 上的浏览器，那样会抢走前台、打断输入法。"""
        for name in ("archive.py", "box.py", "box/tab.py"):
            text = (Path(archive.__file__).parent / name).read_text(encoding="utf-8")
            self.assertNotIn("Application(", text)
            self.assertNotIn("Google Chrome.app", text)


if __name__ == "__main__":
    unittest.main()
