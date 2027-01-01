import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import check_redirects

from sitebuild import inlinks, redirects
from sitebuild.site import BuildError, Site, load_config


class RedirectTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.aliases = {"旧(稿).md": "新/index.md#章节"}
        self.site = Site(self.root, {"plugins": [{"redirects": {"redirect_maps": self.aliases}}]})
        self.site.add("新/index.html", '<article><h2 id="章节"></h2></article>')

    def test_encoded_paths_and_fragment(self):
        lines = redirects.rules(self.site)
        self.assertIn("/%E6%97%A7(%E7%A8%BF).html /%E6%96%B0/index.html#%E7%AB%A0%E8%8A%82 301", lines)
        self.assertIn("/%E6%97%A7%28%E7%A8%BF%29.html /%E6%96%B0/index.html#%E7%AB%A0%E8%8A%82 301", lines)
        self.assertIn("/%E6%96%B0/ /%E6%96%B0/index.html 301", lines)
        self.assertIn("/src/photo/Pindoo_RSS/Q%26A.png https://media.gledos.science/ggame/photo/Pindoo_RSS/Q&A.jxl 301", lines)

    def test_duplicate_yaml_key(self):
        config = self.root / "mkdocs.yml"
        config.write_text("redirect_maps:\n  旧.md: a.md\n  '旧.md': b.md\n", encoding="utf-8")
        with self.assertRaisesRegex(BuildError, "旧.md.*2 和 3"):
            load_config(config)

    def test_old_directory_and_inlinks(self):
        self.aliases["old/index.md"] = "新/index.md#章节"
        self.site.add("old/index.html", "<html></html>")
        aliases = redirects.page_aliases(self.site)
        for path in ("old", "old/", "old/index.html", "新", "新/"):
            with self.subTest(path=path):
                html = f'<article><a href="../{path}?q=1#part">目标</a></article>'
                self.assertEqual(list(inlinks.targets(html, "https://example.org/", "game/a.html", aliases)),
                                 ["新/index.html"])

    def test_data_id_is_not_an_anchor(self):
        self.site["新/index.html"].html = '<article data-id="章节"></article>'
        with self.assertRaisesRegex(BuildError, "锚点不存在"):
            redirects.rules(self.site)

    def test_invalid_mapping(self):
        for dest in ("不存在.md", "新/index.md#缺失", "旧(稿).md", "新/index.html"):
            with self.subTest(dest=dest), self.assertRaises(BuildError):
                self.aliases["旧(稿).md"] = dest
                redirects.rules(self.site)

    def test_never_replace_article(self):
        self.site.add("旧(稿).html", "<article>正文</article>")
        with self.assertRaisesRegex(BuildError, "覆盖正文"):
            redirects.rules(self.site)


class LocalCheckTests(unittest.TestCase):
    @patch("check_redirects.HTTPConnection")
    def test_first_hop(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 301
        rule = ("/a", "/b#title", "301")
        response.getheader.return_value = "http://127.0.0.1:8787/b#title"
        self.assertIsNone(check_redirects.check(rule, 8787))
        connection.return_value.request.assert_called_once_with("GET", "/a")
        for location in (None, "/b", "https://example.org/b#title", "/b%23title"):
            response.getheader.return_value = location
            self.assertTrue(check_redirects.check(rule, 8787))
        response.status = 302
        self.assertTrue(check_redirects.check(rule, 8787))


class InlinksTests(unittest.TestCase):
    def test_count_each_article_once(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        site = Site(root / "site", {"site_url": "https://example.org/",
                                    "plugins": [{"redirects": {"redirect_maps": {"旧.md": "game/b.md#test"}}}]})
        site.add("game/a.html", """
            <a href="c.html">侧栏</a>
            <article>
              <div class="category-listing gg-sub-entries"><div><a href="c.html">卡片</a></div></div>
              <a href="b.html#test">乙</a><a href="../%E6%97%A7.html">乙的旧地址</a>
              <a href="https://example.org/game/b.html?ref=1">乙</a>
              <a href="a.html">自己</a><a href="//other.example/game/c.html">外站</a>
              <a href="/game/d.html">禁抓页</a>
            </article>""")
        for key in "bcd":
            site.add(f"game/{key}.html", "<article></article>")
        site["game/d.html"].no_crawl = True
        files = [inlinks.DOCS / f"game/{key}.md" for key in "abcd"]
        with patch.object(inlinks, "entry_pages", return_value=files):
            inlinks.run(site)
        with (root / ".cache/inlinks.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual(list(csv.reader(f))[1:], [
                ["game/a.html", "0", ""], ["game/c.html", "0", ""], ["game/b.html", "1", "game/a.html"]])
