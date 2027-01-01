# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18"]
# ///
"""备用资料：查重、只存 Zotero、引用时移出来。离线运行：uv run scripts/archive/test_spare.py"""
import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import archive
import spare

FOLDERS = {"R": ["ggame_mac", ""], "S": ["备用", "R"], "U": ["未归类", "S"], "G": ["game", "R"], "P": ["Steam", "G"]}
ITEMS = {"A": {"url": "https://a.cn/1", "collections": ["U"]}, "F": {"parentItem": "A", "url": "https://a.cn/1"},
         "B": {"url": "https://a.cn/2", "collections": ["P"]}}


class Spare(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(spare.zotero_cache, "load", return_value=(ITEMS, FOLDERS)))
        self.enterContext(patch.object(spare, "pages", return_value={"game/甲": "[^1]: <https://a.cn/3>"}))

    def test_folder(self):
        page = archive.ROOT / "docs/game/Steam.md"
        self.assertEqual(spare.folder(page), "ggame_mac/备用/game/Steam")
        self.assertEqual(spare.folder(page, "punish/通报"), "ggame_mac/备用/punish/通报")
        self.assertEqual(spare.folder(None), "ggame_mac/备用/未归类")

    def test_known(self):
        self.assertEqual(spare.known("http://www.a.cn/1/"), "Zotero A（备用/未归类）")
        self.assertEqual(spare.known("https://a.cn/2"), "Zotero B（game/Steam）")
        self.assertEqual(spare.known("https://a.cn/3"), "docs/game/甲.md")
        self.assertEqual(spare.known("https://a.cn/4"), "")

    def test_promote_moves_only_spare_items(self):
        with patch.object(spare, "zot") as zot:
            zot.get.return_value = {"data": {"key": "A", "version": 1, "url": "https://a.cn/1", "collections": ["U", "X"]}}
            self.assertEqual(spare.promote("https://a.cn/1", "P"), "A")
            self.assertEqual(zot.set_collections.call_args.args[1], ["X", "P"])
            zot.set_collections.reset_mock()
            self.assertEqual(spare.promote("https://a.cn/2", "P"), "")
            zot.set_collections.assert_not_called()


class CommandLine(unittest.TestCase):
    def setUp(self):
        self.out = io.StringIO()
        self.enterContext(redirect_stdout(self.out))
        self.enterContext(redirect_stderr(io.StringIO()))
        for name in ("zot", "machine_lock"):
            self.enterContext(patch.object(archive, name))
        for target, name in ((archive.footnote_mod, "open_zotero"), (archive, "load_env"), (archive.uses, "mark")):
            self.enterContext(patch.object(target, name, return_value={}))
        self.known = self.enterContext(patch.object(archive.spare, "known", return_value=""))
        self.promote = self.enterContext(patch.object(archive.spare, "promote"))
        self.save = self.enterContext(patch.object(archive, "save_to_zotero", return_value="K"))
        self.get = self.enterContext(patch.object(archive, "download_original", side_effect=self.download))
        for name in ("ia_save", "ia_existing", "at_save", "channel_step"):
            self.enterContext(patch.object(archive, name, side_effect=AssertionError(name)))
        self.body = "<title>约谈通报</title><p>正文</p>".encode()

    def download(self, source, window=False):
        source.body, source.content_type = self.body, "text/html"
        return False

    def run_cli(self, *args):
        with patch.object(sys, "argv", ["archive.py", "https://a.cn/9", "--no-qwen", *args]):
            archive.main()
        return self.out.getvalue()

    def test_saved_without_footnote_or_web_archive(self):
        out = self.run_cli("--spare")
        self.assertIn("备用：已存进 ggame_mac/备用/未归类", out)
        self.assertNotIn("脚注：", out)
        self.save.assert_called_once()
        self.promote.assert_not_called()

    def test_known_is_not_saved_again(self):
        self.known.return_value = "Zotero A"
        self.assertIn("备用：已经有了，没有再存：Zotero A", self.run_cli("--spare"))
        self.get.assert_not_called()
        self.save.assert_not_called()

    def test_nothing_to_keep_is_not_saved(self):
        self.body = None
        with self.assertRaises(SystemExit):
            self.run_cli("--spare")
        self.save.assert_not_called()

    def test_page_is_needed_for_a_footnote(self):
        with self.assertRaises(SystemExit):
            self.run_cli()

    def test_citing_takes_it_out(self):
        self.promote.return_value = "A"
        with patch.object(archive.footnote_mod, "footnote", return_value="脚注文字"):
            out = self.run_cli("--zotero-only", "--page", str(archive.ROOT / "docs/game/Steam.md"))
        self.assertIn("已移到页面文件夹", out)
        self.assertIn("脚注文字", out)


if __name__ == "__main__":
    unittest.main()
