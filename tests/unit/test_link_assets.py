"""链接图标的域名判断和 css/、js/ 引用的版本号。"""
import unittest

from link_icons import marks
from sitebuild.asset_versions import rewrite


class LinkIconsTest(unittest.TestCase):
    def test_host_boundaries(self):
        for url in ("https://news.cntv.cn/", "https://example.org/?q=https://www.news.cn/",
                    "https://ggame.gledos.science.example.org/"):
            self.assertEqual(marks(url), ["gg-ext"])
        self.assertEqual(marks("https://MP.WEIXIN.QQ.COM:443/a.pdf"),
                         ["gg-site", "gg-s-wechat", "gg-f-file-pdf-box"])
        self.assertEqual(marks("https://www.qq.com/"), ["gg-site", "gg-s-qq"])

    def test_archive_sources(self):
        for source in ("https://www.douban.com:443/", "www.douban.com/",
                       "https://http://www.douban.com/", "https://www.douban.com/?q=www.news.cn/",
                       "https://webcache.googleusercontent.com/search?q=cache:abc:https://www.douban.com/"):
            with self.subTest(source=source):
                self.assertEqual(marks("https://web.archive.org/web/20200101/" + source),
                                 ["gg-site", "gg-s-internetarchive", "gg-o-douban"])


class VersionTest(unittest.TestCase):
    def test_references(self):
        versions = {"css/icons/a.svg": "123", "js/b.js": "456"}
        html = """<script src="../js/b.js"></script><style>url('/css/icons/a.svg')</style>"""
        expected = html.replace("b.js", "b.js?v=456").replace("a.svg", "a.svg?v=123")
        self.assertEqual(rewrite(html, "game/index.html", versions), (expected, 2))
        self.assertEqual(rewrite("url(icons/a.svg)", "css/x.css", versions), ("url(icons/a.svg?v=123)", 1))
        script = 'import("./b.js"); import "../js/b.js"; asset("js/b.js")'
        self.assertEqual(rewrite(script, "js/a.js", versions), (script.replace("b.js", "b.js?v=456"), 3))
        unchanged = expected + '"https://example.org/js/b.js" "/js/b.js#anchor"'
        self.assertEqual(rewrite(unchanged, "index.html", versions), (unchanged, 0))


if __name__ == "__main__":
    unittest.main()
