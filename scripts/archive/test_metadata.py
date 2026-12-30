# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18"]
# ///
"""uv run scripts/archive/test_metadata.py"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import archive
import footnote
import metadata
import zotero_local as zot


class Metadata(unittest.TestCase):
    url = "https://example.org/news/123"
    line = "[^abc]: 甲、乙, 《[公告](https://example.org/news/123)》, 示例网, 2020-05.（参照 2025-01-01）"

    def test_citation(self):
        url, title, values = metadata.citation(self.line)
        self.assertEqual((url, title), (self.url, "公告"))
        self.assertEqual(values["date"], "2020-05")
        self.assertEqual(footnote.authors(values), "甲、乙")
        self.assertEqual(values["websiteTitle"], "示例网")
        for replacement in ["", ", 2020-02-31"]:
            ref = metadata.citation(self.line.replace(", 2020-05", replacement))
            self.assertNotIn("date", ref[2])

    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "x.html"
            path.write_text(f'<meta property="og:url" content="{self.url}">'
                            '<meta property="article:modified_time" content="2019-10-12">'
                            '<meta property="og:site_name" content="刊物">')
            self.assertEqual(metadata.snapshot_fields(path, self.url, "公告"), {"websiteTitle": "刊物"})
            self.assertEqual(metadata.source_fields(self.line, path, self.url, "公告")["date"], "2020-05")
            self.assertEqual(metadata.source_fields(self.line, path, self.url+"4", "公告"), {})

    def test_preserve(self):
        item = dict(title="手写", url=self.url, websiteTitle="example.org", date="2000")
        incoming = dict(title="标题", websiteTitle="示例网", date="2020-05")
        self.assertEqual(metadata.missing_fields(item, incoming), {})
        self.assertEqual(metadata.missing_fields(item, incoming, domain_placeholder=True),
                         {"websiteTitle": "示例网"})

    def test_existing(self):
        item = dict(key="TEST", version=7, itemType="webpage", url=self.url, title="手写", date="2000")
        source = archive.Source(self.url, "标题", "甲", "示例网", "2020-05")
        with patch.object(zot, "find_item", return_value=item), patch.object(zot, "_request") as req:
            changes = {"creators": [{"creatorType": "author", "name": "甲"}], "websiteTitle": "示例网"}
            req.side_effect = [None, {"data": item | changes}]
            self.assertEqual(archive.save_to_zotero(source, "folder", "2025-01-01"), "TEST")
            self.assertEqual(req.call_args_list[0].args, ("PATCH", "/items/TEST", {"version": 7, **changes}))
        with patch.object(zot, "find_item", return_value=item | changes), patch.object(zot, "_request") as req:
            archive.save_to_zotero(source, "folder", "2025-01-01")
            req.assert_not_called()

    def test_clean_author(self):
        for raw, want in (("作者： 甲", "甲"), ("文／乙", "乙"), ("记者:丙", "丙"), ("作者; 丁", "丁"), ("文心", "文心"), ("作者协会", "作者协会")):
            self.assertEqual(metadata.clean_author(raw), want)

    def test_domain_and_title_site(self):
        url = "https://www.example.org/news/1"
        for site, want in (("example.org", True), ("www.example.org", True), ("示例网", False), ("Other.com", False)):
            self.assertEqual(metadata.is_domain(site, url), want, site)
        self.assertTrue(metadata.is_domain("example.org", "https://m.example.org/1"))
        for full, want in (("标题 - 示例网", "示例网"), ("标题_栏目_示例网", ""), ("别的标题 - 示例网", ""), ("标题", "")):
            self.assertEqual(metadata.site_from_title(f"<title>{full}</title>", "标题"), want, full)

    def guess(self, title, qwen=None, **known):
        source = archive.Source(self.url, body=f"<html><title>{title}</title></html>".encode(), **known)
        found = SimpleNamespace(title="标题", author="作者： 甲", sitename="example.org", date=None)
        with patch.object(archive.trafilatura, "extract_metadata", return_value=found):
            archive.guess_metadata(source, qwen)
        return source

    def test_guess_site(self):
        qwen = Mock()
        qwen.available.return_value = True
        qwen.ask.return_value = {"site": "模型认出的网站"}
        source = self.guess("标题 - 示例网")
        self.assertEqual((source.author, source.site), ("甲", "示例网"))
        self.assertEqual(self.guess("标题", qwen).site, "模型认出的网站")
        source = self.guess("标题")
        self.assertEqual(source.site, "example.org")
        self.assertTrue(any("--site" in note for note in source.notes))
        source = self.guess("标题 - 示例网", author="作者：手写", site="example.org")
        self.assertEqual((source.author, source.site), ("作者：手写", "example.org"))

    def test_forum_thread(self):
        post = ('<div class="authi"><a href="u" class="xw1">{}</a></div><em id="authorposton{}">{}</em>')
        for when in ('<span class="poston">发表于</span> 2022-10-6 15:34', '发表于 2022-10-6 15:34', '发表于 <span title="2022-10-6 15:34:01">3&nbsp;天前</span>'):
            page = post.format("楼主", 1, when) + post.format("回帖人", 2, "发表于 2022-10-27 10:44")
            source = archive.Source("https://bbs.example.org/thread-17-1-1.html")
            archive.site_metadata(source, page)
            self.assertEqual((source.author, source.date), ("楼主", "2022-10-06"), when)
        source = archive.Source("https://bbs.example.org/thread-17-1-1.html")
        archive.site_metadata(source, page.replace('"authi"', "authi").replace('"authorposton1"', "authorposton1"))
        self.assertEqual((source.author, source.date), ("楼主", "2022-10-06"))
        for url, author in (("https://bbs.example.org/thread-17-2-1.html", ""), ("https://bbs.example.org/forum.php?mod=viewthread&tid=17", "楼主"),
                            ("https://bbs.example.org/forum.php?mod=viewthread&tid=17&page=2", ""), ("https://bbs.example.org/forum.php?tid=17&page=1", "楼主")):
            source = archive.Source(url)
            archive.site_metadata(source, page)
            self.assertEqual(source.author, author, url)

    def test_date_only_in_link(self):
        link = '<a href="https://docs.example.org/notices/update-2026-11-19/">公告</a>'
        self.assertFalse(archive.date_in_page("2026-11-19", self.url, link))
        self.assertFalse(archive.date_in_page("2026-11-19", self.url, link.replace('"', "")))
        self.assertTrue(archive.date_in_page("2026-11-19", self.url, link + "<p>2026年11月19日</p>"))
        self.assertTrue(archive.date_in_page("2026-11-19", self.url, link.replace("公告", "2026-11-19")))

    def test_copy(self):
        with patch.object(sys, "argv", ["footnote.py", "TEST", "--copy"]), patch.object(sys, "platform", "darwin"), \
                patch.object(footnote, "zotero_ready", return_value=True), \
                patch.object(footnote, "footnote", return_value=self.line), patch("subprocess.run") as run, \
                redirect_stdout(io.StringIO()):
            footnote.main()
            self.assertEqual(run.call_args.kwargs["input"].decode(), self.line)


class UrlDate(unittest.TestCase):
    def test_dates_in_path(self):
        for url, date in {
            "https://www.gov.cn/xinwen/2018-04/27/content_5286499.htm": "2018-04-27",
            "https://techcrunch.com/2023/03/20/google-flags/": "2023-03-20",
            "https://www.news.cn/fortune/20260417/c5baad/c.html": "2026-04-17",
            "https://www.nownews.com/news/6766477": "",
            "https://example.org/20201399/x": "",
            "https://example.org/item/20180427123456": "",
        }.items():
            self.assertEqual(metadata.url_date(url), date, url)


if __name__ == "__main__":
    unittest.main()
