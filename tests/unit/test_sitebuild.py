"""构建流水线的骨架：步骤先后、页面读写、草稿设置、站点地图。"""
from datetime import datetime
from fnmatch import fnmatch
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

import wiki_content
from sitebuild import pipeline, sitemap
from sitebuild.site import DOCS, ROOT, BuildError, Site, load_config, split_article


def step(name, run=lambda site: "", after=()):
    return SimpleNamespace(__name__=f"sitebuild.{name}", run=run, AFTER=after)


class PipelineTest(unittest.TestCase):
    def test_registered_order(self):
        pipeline.check_order()
        names = [pipeline.name(module) for module in pipeline.STEPS]
        self.assertEqual(len(names), len(set(names)))
        for module in pipeline.STEPS:
            self.assertLessEqual(set(getattr(module, "AFTER", ())), set(names), module.__name__)

    def test_only_two_builds_at_once(self):
        from archive import machine_lock
        with TemporaryDirectory() as folder, patch.object(machine_lock, "LOCK_FOLDER", Path(folder)):
            with pipeline.turn():
                self.assertEqual(sorted(path.name for path in Path(folder).iterdir()), ["site-build-2.lock", "site-build.lock"])
        with patch.dict(sys.modules, {"archive.machine_lock": None}):  # 用不了排队锁时照常构建
            with pipeline.turn():
                pass

    def test_wrong_order_stops_before_running(self):
        ran = []
        steps = [step("late", ran.append, after=("early",)), step("early", ran.append)]
        with self.assertRaisesRegex(BuildError, "late 要排在 early 之后"):
            pipeline.run_steps(None, steps)
        self.assertEqual(ran, [])

    def test_error_names_the_step(self):
        def fail(site):
            raise BuildError("模板变了")

        saved = []
        site = SimpleNamespace(save=lambda: saved.append(True))
        with self.assertRaisesRegex(BuildError, "broken：模板变了"):
            pipeline.run_steps(site, [step("broken", fail)])
        self.assertEqual(saved, [True])   # 失败时也写回，方便排查


class SiteTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        (self.root / "game").mkdir()
        (self.root / "index.html").write_text("首页", encoding="utf-8")
        (self.root / "game/a.html").write_text("甲", encoding="utf-8")
        self.site = Site(self.root, {"site_url": "https://example.org"})

    def test_saves_only_changed_pages(self):
        self.assertEqual([page.path for page in self.site], ["game/a.html", "index.html"])
        self.site["game/a.html"].html = "乙"
        self.site["index.html"].html = "首页"
        self.site.add("game/b.html", "丙")
        self.assertEqual((self.root / "game/a.html").read_text(encoding="utf-8"), "甲")
        self.assertEqual([page.path for page in self.site if page.changed], ["game/a.html", "game/b.html"])
        self.site.save()
        self.assertEqual((self.root / "game/a.html").read_text(encoding="utf-8"), "乙")
        self.assertEqual((self.root / "game/b.html").read_text(encoding="utf-8"), "丙")
        self.assertFalse(any(page.changed for page in self.site))

    def test_missing_page(self):
        with self.assertRaisesRegex(BuildError, "game/none.html"):
            self.site["game/none.html"]

    def test_split_article(self):
        html = "<body><article class=x>正文</article></body>"
        self.assertEqual(split_article(html), ("<body>", "<article class=x>正文", "</article></body>"))
        for broken in ("<body></body>", "<article>", "</article><article>"):
            self.assertIsNone(split_article(broken))


class DraftsTest(unittest.TestCase):
    def test_config_copy(self):
        source = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        with TemporaryDirectory() as folder:
            copy = Path(folder) / "mkdocs.yml"
            copy.write_text(pipeline.without_drafts_filter(source), encoding="utf-8")
            expected = load_config()
            del expected["draft_docs"]
            self.assertEqual(load_config(copy), expected)
        with self.assertRaises(BuildError):
            pipeline.without_drafts_filter("site_name: x\n")

    def test_is_draft_matches_config(self):
        patterns = load_config()["draft_docs"].split()

        def by_config(path):
            relative = path.relative_to(DOCS).as_posix()
            return any(relative.startswith(pattern) if pattern.endswith("/") else fnmatch(path.name, pattern)
                       for pattern in patterns)

        pages = list(DOCS.rglob("*.md"))
        self.assertTrue(any(map(by_config, pages)))
        for path in pages:
            self.assertEqual(wiki_content.is_draft(path), by_config(path), path)


class SitemapTest(unittest.TestCase):
    XML = ("<urlset>\n    <url>\n        <loc>https://example.org/index.html</loc>\n    </url>\n"
           "    <url>\n        <loc>https://example.org/catalog.html</loc>\n    </url>\n"
           "    <url>\n        <loc>https://example.org/game/%E7%94%B2.html</loc>\n"
           "        <lastmod>2000-01-01</lastmod>\n    </url>\n</urlset>\n")

    def test_lastmod(self):
        xml = sitemap.add_lastmod(self.XML, {DOCS / "game/甲.md": datetime(2026, 1, 2, 3, 4, 5)})
        self.assertIn("%E7%94%B2.html</loc>\n        <lastmod>2026-01-02T03:04:05+08:00</lastmod>", xml)
        self.assertEqual(xml.count("<lastmod>"), 1)

    def test_two_files(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "sitemap.xml").write_text(self.XML, encoding="utf-8")
            (root / "index.html").write_text('<link rel="canonical" href="https://example.org/index.html">', encoding="utf-8")
            site = Site(root, {"site_url": "https://example.org/"})
            sitemap.run(site)
            self.assertEqual(site["index.html"].html, '<link rel="canonical" href="https://example.org/">')
            full, short = ((root / name).read_text(encoding="utf-8") for name in ("sitemap-full.xml", "sitemap.xml"))
        self.assertNotIn("catalog.html", full)
        self.assertIn("catalog.html", short)
        self.assertNotIn("<lastmod>", short)
        for xml in (full, short):
            self.assertIn("<loc>https://example.org/</loc>", xml)
            self.assertNotIn("https://example.org/index.html", xml)

    def test_index_takes_newest_entry(self):
        dates = sitemap.last_modified()
        folder = DOCS / "game"
        self.assertEqual(dates[folder / "index.md"], max(date for path, date in dates.items() if path.is_relative_to(folder)))
        self.assertEqual(dates[DOCS / "index.md"], max(dates.values()))


if __name__ == "__main__":
    unittest.main()
