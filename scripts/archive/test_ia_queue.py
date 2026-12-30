# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""Internet Archive 的队列。离线运行：uv run scripts/archive/test_ia_queue.py"""
import contextlib
import fcntl
import io
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

import download
import ia_queue
import machine_lock

CDX, PAGE = "https://web.archive.org/cdx/search/cdx?url=a", "https://web.archive.org/web/2020id_/https://a.org/"
SAVE, STATUS = "https://web.archive.org/save", "https://web.archive.org/save/status/spn2-1"
HERE = str(Path(__file__).resolve().parent)


def refused(headers=None):
    return urllib.error.HTTPError(PAGE, 429, "Too Many Requests", headers or {}, None)


class Queue(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(machine_lock, "LOCK_FOLDER", self.folder))
        self.err = self.enterContext(contextlib.redirect_stderr(io.StringIO()))

    def fake_time(self):
        """假的时钟：sleep 直接把时间拨过去。"""
        now = [1_800_000_000.0]
        clock = MagicMock(time=lambda: now[0], monotonic=lambda: now[0], localtime=time.localtime, strftime=time.strftime,
                          sleep=lambda seconds: now.__setitem__(0, now[0] + seconds))
        self.enterContext(patch.object(ia_queue, "time", clock))
        self.enterContext(patch.object(ia_queue, "_waited", 0.0))
        return now

    def test_waiting_is_said_once(self):
        path = self.folder / "zotero.lock"
        self.enterContext(patch.object(machine_lock, "_told", set()))
        with path.open("w") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            for _ in range(2):
                with self.assertRaises(TimeoutError), machine_lock.machine_lock("zotero", wait=1.2):
                    pass
        self.assertEqual(self.err.getvalue().count("排队等待"), 1)

    def test_requests_are_spaced(self):
        now, seen = self.fake_time(), []
        for url in (CDX, CDX, PAGE, PAGE):
            ia_queue.run(url, lambda: seen.append(now[0]))
        self.assertEqual([round(b - a, 3) for a, b in zip(seen, seen[1:])], [ia_queue.SEARCH, 0, ia_queue.OTHER])

    def test_429_stops_everyone_longer_each_time(self):
        now, seen = self.fake_time(), []

        def busy():
            seen.append(now[0])
            raise refused()

        start = ia_queue.clock()
        with self.assertRaises(urllib.error.HTTPError):
            ia_queue.run(PAGE, busy)
        self.assertEqual([b - a for a, b in zip(seen, seen[1:])], [60, 300, 1800])
        self.assertEqual(ia_queue.clock() - start, 0)  # 等的时间不算进「最多等多久」
        ia_queue.run(CDX, lambda: seen.append(now[0]))  # 别的请求也要等
        self.assertEqual(seen[-1] - seen[-2], 3600)
        now[0] += 2 * 3600
        ia_queue.pause(PAGE)  # 过了很久才又一次，从头算
        ia_queue.run(CDX, lambda: seen.append(now[0]))
        self.assertEqual(seen[-1] - seen[-2], 2 * 3600 + 60)

    def test_submissions_have_their_own_pace(self):
        now, seen = self.fake_time(), []
        for url in (SAVE, PAGE, SAVE, STATUS):  # 等着提交的时候，别的照常
            ia_queue.run(url, lambda: seen.append(now[0]))
        self.assertEqual([seen[1] - seen[0], seen[2] - seen[0], seen[3] - seen[2]], [0, ia_queue.SAVE, 0])

    def test_refused_submission_does_not_stop_reading_for_long(self):
        for url in (SAVE, STATUS):
            with self.subTest(url), tempfile.TemporaryDirectory() as folder, patch.object(machine_lock, "LOCK_FOLDER", Path(folder)):
                now = self.fake_time()
                for pause in (60, 300, 1800):
                    start = now[0]
                    ia_queue.pause(url)
                    ia_queue.run(PAGE, lambda: None)
                    self.assertEqual(now[0] - start, 60)
                    ia_queue.run(SAVE, lambda: None)
                    self.assertEqual(now[0] - start, pause)
                start = now[0]
                ia_queue.pause(PAGE)  # 读快照第一次被拒，不接着提交的次数算
                ia_queue.run(SAVE, lambda: None)
                self.assertEqual(now[0] - start, 60)

    def test_waiting_submission_leaves_the_slots_free(self):
        """两个提交都停着时，读快照还能进来。"""
        with patch.object(ia_queue, "OTHER", 0):
            with ia_queue._state() as state:
                state["save_until"] = time.time() + 3
            code = f"""if 1:
                import sys; sys.path.insert(0, {HERE!r})
                import ia_queue, machine_lock; from pathlib import Path
                machine_lock.LOCK_FOLDER = Path({str(self.folder)!r})
                ia_queue.run({SAVE!r}, lambda: None)"""
            waiting = [subprocess.Popen([sys.executable, "-c", code], stderr=subprocess.DEVNULL) for _ in range(2)]
            time.sleep(1)
            started = time.monotonic()
            ia_queue.run(PAGE, lambda: None)
            took, still = time.monotonic() - started, [process.poll() for process in waiting]
            [process.kill() for process in waiting]
            [process.wait() for process in waiting]
        self.assertLess(took, 1)
        self.assertEqual(still, [None, None])

    def test_log_says_what_was_refused(self):
        self.fake_time()
        page = io.BytesIO(b"<html><head><title>x</title></head><h1>Too many requests</h1><p>Your IP 203.0.113.7 is blocked</p></html>")
        errors = [urllib.error.HTTPError(SAVE, 429, "", {"Retry-After": "90"}, page)]
        ia_queue.run(SAVE, lambda: (_ for _ in ()).throw(errors.pop()) if errors else None)
        for part in ("提交新快照", "Retry-After：90", "Too many requests Your IP （IP） is blocked"):
            self.assertIn(part, self.err.getvalue())

    def test_two_429_at_once_count_as_one(self):
        now, start = self.fake_time(), 1_800_000_000.0
        ia_queue.pause(PAGE)
        ia_queue.pause(PAGE)
        ia_queue.run(PAGE, lambda: None)
        self.assertEqual(now[0] - start, 60)

    def test_retry_after(self):
        for value, seconds in (("120", 120), ("5", 60), ("999999", 3600), ("Wed, 21 Oct 2026 07:28:00 GMT", 60)):
            with self.subTest(value), tempfile.TemporaryDirectory() as folder, patch.object(machine_lock, "LOCK_FOLDER", Path(folder)):
                now = self.fake_time()
                start = now[0]
                ia_queue.pause(PAGE, value)
                ia_queue.run(PAGE, lambda: None)
                self.assertEqual(now[0] - start, seconds)

    def test_fetch_waits_and_then_succeeds(self):
        self.fake_time()
        reply = MagicMock(headers={"Content-Type": "text/html"})
        reply.read.return_value = b"ok"
        reply.__enter__.return_value = reply
        with patch.object(download, "open_direct_first", side_effect=[refused(), reply]) as call:
            self.assertEqual(download.fetch(PAGE, tries=1), (b"ok", "text/html"))
        self.assertEqual(call.call_count, 2)
        self.assertIn("429", self.err.getvalue())

    def test_giving_up_still_says_429(self):
        self.fake_time()
        with patch.object(download, "open_direct_first", side_effect=refused()) as call, self.assertRaisesRegex(OSError, "429"):
            download.fetch(PAGE, tries=3)
        self.assertEqual(call.call_count, len(ia_queue.PAUSES))  # 不再乘上 tries

    def test_no_proxy_right_after_429(self):
        down = urllib.error.URLError(ConnectionRefusedError())
        request = download.urllib.request.Request(PAGE)
        with patch.object(download, "straight", side_effect=down), patch.object(download, "PROXY_HOSTS", set()), \
                patch.object(download.urllib.request, "getproxies", return_value={"https": "http://127.0.0.1:1"}), \
                patch.object(download.urllib.request, "proxy_bypass", return_value=False), \
                patch.object(download.urllib.request, "urlopen", return_value="代理") as proxy:
            ia_queue.pause(PAGE)
            with self.assertRaises(urllib.error.URLError):
                download.open_direct_first(request, 5)
            self.assertFalse(proxy.called)
            (self.folder / "internet-archive.json").unlink()
            self.assertEqual(download.open_direct_first(request, 5), "代理")

    def test_other_sites_do_not_queue(self):
        with patch.object(machine_lock, "machine_lock") as lock:
            self.assertEqual(ia_queue.run("https://a.org/", lambda: 1), 1)
        self.assertFalse(lock.called)

    def test_two_at_a_time_across_processes_and_threads(self):
        """几个进程、每个几条线程一起抢，同时进来的不超过两个；占着同名锁的旧工具也算一路。"""
        code = f"""if 1:
            import sys, threading, time; sys.path.insert(0, {HERE!r})
            import ia_queue, machine_lock; from pathlib import Path
            machine_lock.LOCK_FOLDER = Path({str(self.folder)!r}); ia_queue.OTHER = 0
            def go():
                with ia_queue.turn({PAGE!r}):
                    print("+", time.time(), flush=True); time.sleep(0.6); print("-", time.time(), flush=True)  # 比抢锁的间隔 0.5 秒长，一定会碰上
            def old():
                with machine_lock.machine_lock("internet-archive"): go()
            threads = [threading.Thread(target=go) for _ in range(3)] if sys.argv[1] != "old" else [threading.Thread(target=old)]
            [t.start() for t in threads]; [t.join() for t in threads]"""
        running = [subprocess.Popen([sys.executable, "-c", code, name], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
                   for name in ("a", "b", "c", "old")]
        events = sorted((float(line.split()[1]), line[0]) for process in running for line in process.communicate(timeout=60)[0].splitlines())
        inside = most = 0
        for _, kind in events:
            inside += 1 if kind == "+" else -1
            most = max(most, inside)
        self.assertEqual((len(events), inside, most), (20, 0, 2))

    def test_threads_in_one_process(self):
        with patch.object(ia_queue, "OTHER", 0):
            threads = [threading.Thread(target=ia_queue.run, args=(PAGE, lambda: time.sleep(0.01))) for _ in range(8)]
            [thread.start() for thread in threads]
            [thread.join(20) for thread in threads]
        self.assertEqual(machine_lock._held.get(ia_queue.NAME), 0)


if __name__ == "__main__":
    unittest.main()
