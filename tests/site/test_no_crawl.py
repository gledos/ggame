"""从源文件核对禁抓清单、黑幕和公开导出。"""
import json
from pathlib import Path
import unittest
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

from bs4 import BeautifulSoup
from wiki_content import DOCS, read_meta

SITE = Path(__file__).resolve().parents[2] / "site"


class NoCrawlTest(unittest.TestCase):
    def test_exports(self):
        blocked = set()
        for source in DOCS.rglob("*.md"):
            file = SITE / source.relative_to(DOCS).with_suffix(".html")
            if not file.is_file():
                continue
            meta = read_meta(source) or {}
            if meta.get("reading_password") or meta.get("no_crawl"):
                blocked.add("/" + file.relative_to(SITE).as_posix())
                with self.subTest(file=file):
                    self.check_page(file, meta)

        self.assertEqual(set(json.loads((SITE / "no-crawl.json").read_text(encoding="utf-8"))), blocked)
        self.assertIn("no-crawl.json", (SITE / ".assetsignore").read_text().splitlines())
        robots = unquote((SITE / "robots.txt").read_text(encoding="utf-8")).splitlines()
        links = unquote((SITE / "llms-pages.txt").read_text(encoding="utf-8"))
        for path in blocked:
            md = path.removesuffix(".html") + ".md"
            self.assertIn(f"Disallow: {path}", robots)
            self.assertIn(f"Disallow: {md}", robots)
            self.assertNotIn(md + ">", links)

        urls = []
        for name in ("sitemap.xml", "sitemap-full.xml"):
            urls.extend(loc.text for loc in ElementTree.parse(SITE / name).findall(".//{*}loc"))
        for file in SITE.glob("feed_rss_*.xml"):
            urls.extend(item.findtext("link") for item in ElementTree.parse(file).findall(".//item"))
        for file in SITE.glob("feed_json_*.json"):
            urls.extend(item["url"] for item in json.loads(file.read_text(encoding="utf-8"))["items"])
        self.assertFalse(blocked.intersection(unquote(urlsplit(url).path) for url in urls))

    def check_page(self, file, meta):
        page = BeautifulSoup(file.read_text(encoding="utf-8"), "html.parser")
        self.assertIn("noindex", page.select_one('meta[name="robots"]')["content"])
        self.assertIsNone(page.select_one('[data-pagefind-body], link[type="text/markdown"]'))
        self.assertFalse(file.with_suffix(".md").exists())
        if not meta.get("reading_password"):
            self.assertIsNone(page.select_one(".gg-curtain"))
            return
        self.assertTrue(page.select_one(".gg-curtain")["data-sealed"])
        self.assertIsNone(page.select_one("[data-password], .gg-masked a[href], .md-nav--secondary"))
        self.assertIn("reading-curtain.css", str(page.head))
        self.assertEqual(len(page.select('script[src*="/reading-curtain.js"]')), 1)
        self.assertIsNotNone(page.select_one(".gg-masked"))
