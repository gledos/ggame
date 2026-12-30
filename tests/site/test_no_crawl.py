"""检查禁止抓取的页面及其公开导出。"""
import json
from pathlib import Path
import unittest
from urllib.parse import unquote
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[2] / "site"


class NoCrawlTest(unittest.TestCase):
    def test_ajian(self):
        path = "people/阿健.html"
        page = (SITE / path).read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex, nofollow, nosnippet, noimageindex">', page)
        self.assertNotIn("data-pagefind-body", page)
        self.assertNotIn('type="text/markdown"', page)
        self.assertFalse((SITE / "people/阿健.md").exists())
        robots = unquote((SITE / "robots.txt").read_text(encoding="utf-8")).splitlines()
        for ext in ("html", "md"):
            self.assertIn(f"Disallow: /people/阿健.{ext}", robots)
        for name in ("sitemap.xml", "sitemap-full.xml", "llms-pages.txt", "pagefind/titles.json"):
            self.assertNotIn("阿健", unquote((SITE / name).read_text(encoding="utf-8")), name)
        for file in SITE.glob("feed_rss_*.xml"):
            for item in ElementTree.parse(file).findall(".//item"):
                self.assertFalse(unquote(item.findtext("link")).endswith(path), file)
        for file in SITE.glob("feed_json_*.json"):
            for item in json.loads(file.read_text(encoding="utf-8"))["items"]:
                self.assertFalse(unquote(item["url"]).endswith(path), file)
