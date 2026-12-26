# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0"]
# ///
"""uv run scripts/archive/test_metadata.py"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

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

    def test_copy(self):
        with patch.object(sys, "argv", ["footnote.py", "TEST", "--copy"]), patch.object(sys, "platform", "darwin"), \
                patch.object(footnote, "footnote", return_value=self.line), patch("subprocess.run") as run, \
                redirect_stdout(io.StringIO()):
            footnote.main()
            self.assertEqual(run.call_args.kwargs["input"].decode(), self.line)


if __name__ == "__main__":
    unittest.main()
