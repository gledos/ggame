# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""读网页和旧快照。离线运行：uv run scripts/archive/test_read.py"""
import contextlib
import io
import json
import subprocess
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import MagicMock, patch

import read

BODY = "这一段写了这个软件什么时候下架，下架以后开发者又说了什么。" * 12
GOOD = f"<html><head><title>软件下架 &amp; 说明</title><style>a{{}}</style></head><body><p>{BODY}</p><p>第二段</p></body></html>"
CHECK = "<html><head><title>Just a moment...</title></head><body>请稍候</body></html>"
WAYBACK = "https://web.archive.org/web/20200429112233/https://a.example/1"


def html(text: str) -> tuple[bytes, str]:
    return text.encode(), "text/html; charset=utf-8"


def http(code: int, url: str = WAYBACK) -> OSError:
    return OSError(f"下载失败：{url}（HTTP Error {code}: x）")


class Reading(unittest.TestCase):
    def setUp(self):
        self.out = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def go(self, *sources, answers=(), anything=False, wait=False):
        self.said = io.StringIO()
        with patch.object(read, "fetch", side_effect=list(answers)) as self.fetch, contextlib.redirect_stdout(self.said):
            return read.run(self.out, [read.parse(source) for source in sources], anything, wait)

    def names(self):
        return sorted(path.name for path in self.out.iterdir())

    def test_what_a_source_is(self):
        home = read.archive_today.AT_HOME
        for source, expected in (
            (f"a={WAYBACK}", ("a", "ia", WAYBACK)), ("a=AbCdE", ("at-a", "at", home + "AbCdE")), ("AbCdE", ("at-AbCdE", "at", home + "AbCdE")),
            ("a=https://archive.ph/AbCdE", ("at-a", "at", home + "AbCdE")), ("a=https://a.example/?x=1", ("a", "web", "https://a.example/?x=1")),
            ("存/b.html", ("b", "file", "存/b.html")), ("https://a.example/?x=1", ("https_a_example_x_1", "web", "https://a.example/?x=1")),
        ):
            item = read.parse(source)
            self.assertEqual((item.name, item.kind, item.url), expected, source)
        with self.assertRaisesRegex(ValueError, "--page"):
            read.parse("a=software/flickr")

    def test_snapshots_cited_by_an_old_page(self):
        repo = Path(self.enterContext(tempfile.TemporaryDirectory()))
        page = repo / "docs/software/甲.md"
        page.parent.mkdir(parents=True)
        page.write_text("[^a]: 甲（参照 [Internet Archive](https://web.archive.org/web/20200101000000/https://a.org/x_(y))）\n"
                        "[^b]: 乙（参照 [Internet Archive](https://web.archive.org/web/20200101000000id_/https://b.org/)）\n"
                        "[^c]: 丙（参照 [Internet Archive](https://web.archive.org/web/20200101000000/https://a.org/x_(y))）\n", encoding="utf-8")
        run = lambda *args: subprocess.run(["git", "-C", str(repo), "-c", "user.name=x", "-c", "user.email=x", *args], check=True, capture_output=True)  # noqa: E731
        run("init", "-q"), run("add", "."), run("commit", "-qm", "x")
        real = subprocess.run
        with patch.object(read.subprocess, "run", side_effect=lambda args, **kw: real(args, cwd=repo, **kw)):
            for written in ("k=software/甲", "k=docs/software/甲.md"):
                self.assertEqual([(item.name, item.url) for item in read.cited(written, "HEAD")], [
                    ("k-20200101000000", "https://web.archive.org/web/20200101000000/https://a.org/x_(y)"),
                    ("k-20200101000000-2", "https://web.archive.org/web/20200101000000/https://b.org/")])
            with self.assertRaisesRegex(ValueError, "没有 docs/software/乙.md"):
                read.cited("k=software/乙", "HEAD")

    def test_page_and_text(self):
        self.assertEqual(self.go(f"a={WAYBACK}", answers=[html(GOOD)]), 0)
        self.assertEqual(self.fetch.call_args.args[0], WAYBACK.replace("/https", "id_/https"))
        self.assertEqual((self.out / "a.txt").read_text(encoding="utf-8"), f"URL {WAYBACK}\nTITLE 软件下架 & 说明\n软件下架 & 说明 {BODY}\n 第二段")
        self.assertEqual(self.go(f"a={WAYBACK}"), 0)  # 已有的不再读
        self.assertFalse(self.fetch.called)

    def test_bad_pages_are_errors(self):
        article = f"<html><head><title>收不到手机验证码怎么办 - 某论坛，很长的一个帖子标题</title></head><body><p>一直收不到验证码。{BODY}</p></body></html>"
        shell = "<html><head><title>某某软件</title><script>1</script></head><body></body></html>"
        for page, said in ((CHECK, "验证页"), ("<html><title>Internet Archive: Temporarily Offline</title><p>We are down</html>", "出错页"),
                           ("<html><title>Wayback Machine</title><p>Hrm.</html>", "出错页"), (shell, "只有脚本"), ("<html><body></body></html>", "空白页"),
                           (f"<html><title>a.org | 520: Web server is returning an unknown error</title><p>{BODY}</html>", "出错页"),
                           ("<html><title>404 - 页面不存在</title><p>返回首页</html>", "不存在")):
            self.assertEqual(self.go(f"a={WAYBACK}", answers=[html(page)]), 1, page)
            self.assertIn(said, self.said.getvalue())
            self.assertEqual(self.names(), ["a.坏页.html"])
        self.assertEqual(self.go(f"a={WAYBACK}", answers=[html(article)]), 0)
        self.assertIn("⚠️ 里面有「验证码」", self.said.getvalue())
        self.assertEqual(self.names(), ["a.html", "a.txt"])  # 读到好的，就不留坏的
        self.assertEqual(self.go("b=https://web.archive.org/web/2020/https://b.example/", answers=[html(CHECK)], anything=True), 0)
        self.assertIn("b.txt", self.names())

    def test_bad_pages_kept_by_the_old_tool_are_read_again(self):
        (self.out / "a.html").write_text(CHECK, encoding="utf-8")
        (self.out / "a.txt").write_text("URL x\nTITLE Just a moment...\n请稍候", encoding="utf-8")
        self.assertEqual(self.go(f"a={WAYBACK}", answers=[http(503)]), 1)
        self.assertEqual(self.names(), ["a.坏页.html", "a.坏页.txt"])

    def test_only_a_real_429_stops_the_rest(self):
        """20200429 这样的时间里也有 429。"""
        other = WAYBACK.replace("0429", "0501")
        self.assertEqual(self.go(f"a={WAYBACK}", f"b={other}", answers=[http(404), html(GOOD)]), 1)
        self.assertIn("b.txt", self.names())
        with patch("archive.download_original", side_effect=lambda source: setattr(source, "body", GOOD.encode())):
            self.assertEqual(self.go(f"c={WAYBACK}", f"d={other}", "e=https://a.example/", answers=[http(429)]), 4)
        self.assertEqual(self.fetch.call_count, 1)
        self.assertIn("没读到 2 份：c d", self.said.getvalue())
        self.assertIn("e.txt", self.names())  # 不靠 Internet Archive 的照常读

    def test_original_page_that_cannot_be_read(self):
        def fail(source):
            source.notes.append("原网页下载失败：HTTP Error 404: Not Found")

        for action, said in ((fail, "404"), (lambda _source: None, "拦截脚本")):
            with patch("archive.download_original", side_effect=action):
                self.assertEqual(self.go("a=https://a.example/"), 1)
            self.assertIn(said, self.said.getvalue())
        self.assertEqual(self.names(), [])

    def test_original_pages_are_read_together(self):
        together = threading.Barrier(read.PAGES, timeout=5)  # 没有同时读三个就会超时

        def page(source):
            together.wait()
            if "/b" in source.url:
                raise OSError("断了")
            source.body = GOOD.encode()

        with patch.object(read, "ProcessPoolExecutor", ThreadPoolExecutor), patch("archive.download_original", side_effect=page):
            self.assertEqual(self.go("a=https://a.example/a", "b=https://a.example/b", "c=https://a.example/c", f"d={WAYBACK}", answers=[html(GOOD)]), 1)
        self.assertEqual([name for name in self.names() if name.endswith(".txt")], ["a.txt", "c.txt", "d.txt"])
        self.assertIn("没读到 1 份：b", self.said.getvalue())

    def test_other_files(self):
        cdx = "https://web.archive.org/cdx/search/cdx?url=a.example"
        source = self.out / "旧.html"
        source.write_bytes(GOOD.replace("<head>", '<head><meta charset="gb2312">').encode("gb18030"))
        with patch("archive.download_original", side_effect=lambda source: (setattr(source, "body", b"org,example)/ 20200101000000 https://a.example/ text/html 200"),
                                                                            setattr(source, "content_type", "text/plain"))):
            self.assertEqual(self.go(f"list={cdx}", f"p={WAYBACK}", f"j={WAYBACK}", f"i={WAYBACK}", str(source),
                                     answers=[(b"%PDF-1.4", "application/pdf"), (b'{"a": "' + b"x" * 60 + b'"}', "application/json"), (b"\x89PNG\0", "image/png")]), 1)
        self.assertEqual(self.names(), ["j.json", "list.txt", "p.pdf", "旧.html", "旧.txt"])
        self.assertIn(BODY, (self.out / "旧.txt").read_text(encoding="utf-8"))
        self.assertIn("不是网页（image/png）", self.said.getvalue())

    def test_list_of_snapshots(self):
        listing = "list=https://web.archive.org/cdx/search/cdx?url=a.example&fl=timestamp,statuscode"
        for body, code, said in ((b"\n", 1, "没有符合条件的快照"), (b"20200101000000 200\n", 0, "原样存下")):
            with patch("archive.download_original", side_effect=lambda source: (setattr(source, "body", body), setattr(source, "content_type", "text/plain"))):
                self.assertEqual(self.go(listing), code)
            self.assertIn(said, self.said.getvalue())
        self.assertEqual((self.out / "list.txt").read_bytes(), b"20200101000000 200\n")

    def test_archive_today(self):
        page = {"l": "http://archive.today/2021.01.16-124948/https://a.example/1", "from": [], "title": "标题", "text": BODY, "lost": 2}
        tab = MagicMock()
        tab.return_value.__enter__.return_value.html.return_value = "<html>源码</html>"
        with patch.object(read, "BoxTab", tab), patch.object(read.archive_today, "at_visit") as visit:
            visit.side_effect = [(page, False), ({}, False), (page | {"title": "Just a moment..."}, False)]
            self.assertEqual(self.go("a=AbCdE", "b=BbCdE", "c=CbCdE"), 1)
            self.assertEqual(self.names(), ["at-a.html", "at-a.txt", "at-c.坏页.html"])
            head, _, text = (self.out / "at-a.txt").read_text(encoding="utf-8").partition("\n\n")
            self.assertEqual((json.loads(head), text), ({"o": "https://a.example/1", "l": page["l"], "t": "标题"}, BODY))
            self.assertIn("缺图 2", self.said.getvalue())
            visit.side_effect = [(page, False), read.archive_today.CaptchaNeeded()]
            self.assertEqual(self.go("a=AbCdE", "d=DbCdE", "e=EbCdE", "f=FbCdE", f"g={WAYBACK}", answers=[http(429)]), 3)
            self.assertIn("没读的：at-e at-f", self.said.getvalue())
            with patch.object(read.box, "wait") as wait:  # --wait：点完从停下的那份接着读，前面读过的不重读
                visit.reset_mock()
                visit.side_effect = [(page, False), read.archive_today.CaptchaNeeded(), (page, False), ({}, False), (page, False)]
                self.assertEqual(self.go("i=IbCdE", "j=JbCdE", "k=KbCdE", "l=LbCdE", wait=True), 1)
                self.assertEqual((wait.call_count, visit.call_count), (1, 5))
                self.assertIn("没读到 1 份：at-k", self.said.getvalue())
                wait.reset_mock()
                visit.side_effect = read.archive_today.CaptchaNeeded()  # 点了也没用时不会一直等
                self.assertEqual(self.go("m=MbCdE", wait=True), 3)
                self.assertEqual(wait.call_count, read.AGAIN)
            visit.side_effect = None
            tab.side_effect = read.BoxError("没有启动")
            self.assertEqual(self.go("h=HbCdE"), 1)
            self.assertIn("虚拟屏幕用不了", self.said.getvalue())


if __name__ == "__main__":
    unittest.main()
