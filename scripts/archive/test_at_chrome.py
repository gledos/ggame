# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0"]
# ///
"""离线运行：uv run scripts/archive/test_at_chrome.py"""
import contextlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import archive
import machine_lock

URL = "https://example.org/news/1"
TEXT = "这是一段用来核对的正文，写了活动时间和处理结果。" * 8
HOME = "https://archive.is/"


def saved(code="AbCdE", day="2026.12.28-080000", url=URL, text=TEXT):
    return f'''<html><body><div id="HEADER"><input value="{url}"></div>
<input id="SHARE_SHORTLINK" value="{HOME}{code}"><input id="SHARE_LONGLINK" value="{HOME}{day}/{url}">
<div id="CONTENT"><script>var hidden = 1</script><p>{text}</p></div></body></html>'''


OLD = saved("OldOn", "2023.01.02-030405", text="完全不同的旧内容，讲的是另外一件事情。" * 8)
OLD_LINK = f"https://archive.today/2023.01.02-030405/{URL}"


class FakeTab:
    """每次打开网页，依次停在一组 (网址, 标题, 网页)；同一状态会连续出现几次。"""

    def __init__(self, *visits):
        self.visits, self.opened, self.shown, self.reads, self.now = list(visits), [], 0, 0, []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        pass

    def open(self, url):
        self.opened.append(url)
        self.now = [step for step in self.visits.pop(0) for _ in range(4)]

    def show(self):
        self.shown += 1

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
    @contextlib.contextmanager
    def lock(self, _name, **_options):
        yield

    def test_other_tab_solves_the_captcha(self):
        @contextlib.contextmanager
        def busy(_name):
            now.append(60)  # 等别的标签页验证了一分钟
            yield
        now, self.lock = [0], busy
        with patch.object(archive.time, "monotonic", lambda: now[-1]):
            links = self.save([(HOME + "submit/?url=x", "archive.is", "验证页")], [(HOME + "AbCdE", "新闻", saved())])
        self.assertEqual(links[1], "https://archive.today/AbCdE")
        self.assertEqual((self.notify.call_count, self.tab.opened[1]), (0, HOME + "submit/?url=x"))

    def test_lock_lets_three_in(self):
        """锁按文件算，所以在同一进程里绕开嵌套计数也能测。"""
        with tempfile.TemporaryDirectory() as folder, patch.object(machine_lock, "LOCK_FOLDER", Path(folder)), \
                contextlib.redirect_stderr(None), contextlib.ExitStack() as held:
            def take():
                machine_lock._held.clear()
                return machine_lock.machine_lock("chrome", wait=0, slots=3)
            for _ in range(3):
                held.enter_context(take())
            with self.assertRaises(TimeoutError):
                held.enter_context(take())

    def save(self, *visits, original=TEXT, **options):
        self.tab, self.notes = FakeTab(*visits), []
        with (patch.object(archive, "ChromeTab", return_value=self.tab), patch.object(archive.time, "sleep"),
              patch.object(archive, "log"), patch.object(archive, "notify") as self.notify,
              patch.object(archive, "machine_lock", self.lock), patch.object(archive.sites, "remember") as self.remember):
            return archive.at_save(URL, original, self.notes, **options)

    def test_captcha_notifies_once_and_reads_once(self):
        links = self.save([(HOME + "submit/?url=x", "archive.is", "验证页"), (HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved())])
        self.assertEqual(links, (f"https://archive.today/2026.12.28-080000/{URL}", "https://archive.today/AbCdE"))
        self.assertEqual((self.notify.call_count, self.tab.shown, self.tab.reads, self.notes), (1, 1, 1, []))
        self.remember.assert_called_once_with("at", URL, True, "")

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

    def test_previous_page_is_not_taken(self):
        with self.assertRaisesRegex(RuntimeError, "对不上"):
            self.save([(HOME + "AbCdE", "新闻", OLD)])

    def test_rejects_other_pages_and_error_pages(self):
        with self.assertRaises(archive.ArchiveMismatch):
            self.save([(HOME + "AbCdE", "新闻", saved(url="https://example.org/other"))])
        with self.assertRaisesRegex(RuntimeError, "验证页或错误页"):
            self.save([(HOME + "wip/AbCdE", "", ""), (HOME + "AbCdE", "新闻", saved(text="Access denied"))])
        self.assertIs(self.remember.call_args.args[2], False)

    def test_closed_tab_stops_at_once(self):
        with self.assertRaises(archive.ChromeTabClosed):
            self.save([archive.ChromeTabClosed("关了")])

    def test_page_text_leaves_out_scripts(self):
        self.assertNotIn("hidden", archive.at_page(saved())["text"])

    def test_picks_the_everyday_chrome(self):
        main = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        listing = f"  11 {main} --headless --user-data-dir=/tmp/x\n  12 {main} --user-data-dir=/tmp/y\n  13 {main}\n"
        with patch.object(archive.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, listing, "")):
            self.assertEqual(archive.chrome_pid(), "13")


if __name__ == "__main__":
    unittest.main()
