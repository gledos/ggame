# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18"]
# ///
"""离线运行：uv run scripts/archive/test_zotero_only.py"""
import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import archive


class ZoteroOnly(unittest.TestCase):
    url = "https://example.org/news/12345"

    def setUp(self):
        self.out, self.err = io.StringIO(), io.StringIO()
        self.enterContext(redirect_stdout(self.out))
        self.enterContext(redirect_stderr(self.err))
        self.zot = self.enterContext(patch.object(archive, "zot"))
        self.enterContext(patch.object(archive, "machine_lock"))
        self.enterContext(patch.object(archive.spare, "promote", return_value=""))
        self.mark = self.enterContext(patch.object(archive.uses, "mark", side_effect=lambda key, kinds: kinds))
        self.open_zotero = self.enterContext(patch.object(archive.footnote_mod, "open_zotero"))
        self.env = self.enterContext(patch.object(archive, "load_env", return_value={}))
        self.fetch = self.enterContext(patch.object(archive, "fetch"))
        self.read = self.enterContext(patch.object(archive.footnote_mod, "fetch"))
        for name in ("ia_save", "ia_existing", "tweet_snapshots", "at_save", "headless_fetch", "browser_fetch"):
            self.enterContext(patch.object(archive, name, side_effect=AssertionError(name)))

    def run_cli(self, *args):
        page = archive.ROOT / "docs/game/Minecraft.md"
        with patch.object(sys, "argv", ["archive.py", self.url, "--page", str(page), *args]):
            archive.main()

    def test_source_and_attachment(self):
        pdf = self.url + ".pdf"
        self.fetch.side_effect = [(b"<html><title>News</title></html>", "text/html"), (b"%PDF-", "application/pdf")]
        items = {}
        self.zot.find_item.return_value = None
        self.zot.has_file.return_value = False
        self.zot.create_item.side_effect = lambda data: items.update({data["url"]: data}) or data["url"]
        self.read.side_effect = lambda key: (items[key], {}, [])
        with patch.object(archive.footnote_mod, "policy_entry", side_effect=AssertionError("policy_entry")):
            self.run_cli("--zotero-only", "--no-qwen", "--title", "发售公告", "--date", "2020-11-13", "--uses", "text",
                         "--attach", pdf, "--attach-title", "日期表")
        self.env.assert_not_called()
        self.assertEqual(self.open_zotero.call_count, 2)  # 开头一次；存之前再确认一次，排队时 Zotero 可能崩溃
        self.assertEqual([c.args[0] for c in self.fetch.call_args_list], [self.url, pdf])
        self.assertEqual([c.args[1].suffix for c in self.zot.attach_file.call_args_list], [".html", ".pdf"])
        self.zot.add_link.assert_not_called()
        self.mark.assert_called_once_with(self.url, ("text",))
        self.assertIn("[^12345]: 《[发售公告]", self.out.getvalue())
        self.assertIn("附件：〈[日期表]", self.out.getvalue())
        self.assertNotIn("网络存档", self.err.getvalue() + self.out.getvalue())

    def test_existing_links_survive(self):
        self.read.return_value = ({"url": self.url, "title": "资料", "accessDate": "2026-12-01"}, {},
                                  [{"title": "Internet Archive", "linkMode": "linked_url", "url": self.url + "/old"}])
        line = archive.footnote_mod.footnote("KEY", [], None, related=True, zotero_only=True)
        self.assertIn("[Internet Archive]", line)
        self.assertTrue(line.startswith("> + "))

    def test_regenerate_without_archive_warning(self):
        self.read.return_value = ({"url": self.url, "title": "资料", "accessDate": "2026-12-01"}, {}, [])
        with patch.object(sys, "argv", ["footnote.py", "KEY", "--zotero-only"]):
            archive.footnote_mod.main()
        self.assertTrue(self.out.getvalue().strip().endswith("（参照 2026-12-01）"))
        self.assertEqual(self.err.getvalue(), "")

    def test_conflict(self):
        with self.assertRaises(SystemExit) as error:
            self.run_cli("--zotero-only", "--no-zotero")
        self.assertEqual(error.exception.code, 2)
        self.env.assert_not_called()
        self.fetch.assert_not_called()

    def test_skip_at_still_needs_ia(self):
        with self.assertRaisesRegex(SystemExit, "Internet Archive"):
            self.run_cli("--skip-at")
        self.env.assert_called_once_with("ia-s3.env")


if __name__ == "__main__":
    unittest.main()
