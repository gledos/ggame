# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0"]
# ///
"""先沿用旧快照、没有才存新的。离线运行：uv run scripts/archive/test_reuse_snapshot.py"""
import io
import unittest
from contextlib import redirect_stderr
from unittest.mock import MagicMock, patch

import archive
from archive import Verdict

URL = "https://example.org/news/1"
NEW, OLD, OLDER = (f"https://web.archive.org/web/{t}/{URL}" for t in ("20261228000000", "20250101000000", "20240101000000"))
OK, BAD, UNSURE = (Verdict(s, s) for s in ("ok", "incomplete", "uncertain"))


class ReuseSnapshot(unittest.TestCase):
    def run_process(self, existing, verdicts, save=NEW, failures=None, **options):
        """verdicts：快照网址 → 核对结论。"""
        self.source = archive.Source(URL, "", "", "", "")
        self.source.body, self.source.content_type = b"original", "text/html"
        raw = {archive.ia_raw(url): url for url in verdicts}
        with (redirect_stderr(io.StringIO()),
              patch.object(archive, "download_original", return_value=False),
              patch.object(archive.footnote_mod, "archive_policy", return_value=("", "")),
              patch.object(archive, "ia_existing", return_value=existing),
              patch.object(archive, "ia_save", side_effect=[save]) as self.save,
              patch.object(archive, "at_save", return_value=("long", "short")) as self.at,
              patch.object(archive.time, "sleep"),
              patch.object(archive, "fetch", side_effect=self.fake_fetch(raw, failures or {})),
              patch.object(archive, "verify", side_effect=lambda body, snap, *a: verdicts[snap.decode()])):
            archive.process(self.source, {"IA_ACCESS_KEY": "x"}, MagicMock(), False, **options)

    def test_good_old_snapshot_is_reused(self):
        self.run_process([OLD], {OLD: OK})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()
        self.at.assert_not_called()

    def test_second_old_snapshot(self):
        self.run_process([OLDER, OLD], {OLDER: BAD, OLD: OK})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()

    @staticmethod
    def fake_fetch(raw, failures):
        """failures：快照网址 → 前几次返回 503。"""
        left = {archive.ia_raw(url): times for url, times in failures.items()}

        def fetch(url, *_args, **_options):
            if left.get(url, 0) > 0:
                left[url] -= 1
                raise OSError("503")
            return raw[url].encode(), "text/html"
        return fetch

    def test_503_is_retried(self):
        self.run_process([OLD], {OLD: OK}, failures={OLD: 1})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()

    def test_all_old_unreachable_uses_oldest(self):
        self.run_process([OLDER, OLD], {OLDER: OK, OLD: OK}, failures={OLDER: 99, OLD: 99})
        self.assertEqual((self.source.ia, self.source.verdict.status), (OLDER, "unchecked"))
        self.save.assert_not_called()
        self.at.assert_not_called()

    def test_saved_elsewhere_and_unreachable_is_dropped(self):
        other = "https://web.archive.org/web/20261228000000/https://example.org/other"
        self.run_process([], {other: OK}, save=other, failures={other: 99})
        self.assertEqual((self.source.ia, self.source.verdict.status), ("", "incomplete"))

    def test_quotes_do_not_matter(self):
        self.assertEqual(archive.coverage("He said “it’s not available” today", "he said \"it's not available\" today"), 1.0)

    def test_gb_encoded_page(self):
        page = '<html><head><meta charset="gb2312"><title>昆仑万维</title></head><body>转让</body></html>'
        self.assertIn("昆仑万维", archive.decode_html(page.encode("gb18030")))

    def test_logo_footnote_is_not_reused(self):
        body = f"《[标志]({URL})》, 网站.（参照 2026-12-28）"
        choose = archive.footnote_mod.choose_label
        self.assertFalse(choose(URL, {"logo": body})[1])
        self.assertFalse(choose(URL, {"logo-white": body})[1])
        self.assertEqual(choose(URL, {"logout": body}), ("logout", True))

    def test_saved_but_unreachable_is_kept(self):
        self.run_process([], {NEW: OK}, failures={NEW: 99})
        self.assertEqual((self.source.ia, self.source.verdict.status), (NEW, "unchecked"))
        self.at.assert_not_called()

    def test_text_after_stray_html_end_tag(self):
        text = "为了加强和保障国家情报工作，维护国家安全和利益，根据宪法，制定本法。"
        page = f"<html><body><ul><li>首页</li></ul></html><div><p>{text}</p><p>{text}</p></div></body></html>"
        self.assertIn(text, archive.page_text(page.encode()))

    def test_oldest_first(self):
        self.run_process([OLDER, OLD], {OLDER: OK, OLD: OK})
        self.assertEqual(self.source.ia, OLDER)

    def test_newest_is_tried_after_three_oldest(self):
        bad = [f"https://web.archive.org/web/2023010{n}000000/{URL}" for n in range(1, 6)]
        self.run_process([*bad, OLD], {**dict.fromkeys(bad, BAD), OLD: OK})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()

    def test_none_saves_new(self):
        self.run_process([], {NEW: OK})
        self.assertEqual(self.source.ia, NEW)
        self.save.assert_called_once()

    def test_mismatched_old_saves_new_and_warns(self):
        self.run_process([OLD], {OLD: BAD, NEW: OK})
        self.assertEqual(self.source.ia, NEW)
        self.assertTrue(any(OLD in note for note in self.source.notes))

    def test_uncertain_old_is_only_a_fallback(self):
        self.run_process([OLD], {OLD: UNSURE, NEW: OK})
        self.assertEqual(self.source.ia, NEW)
        self.run_process([OLD], {OLD: UNSURE}, save=RuntimeError("存不了"))
        self.assertEqual(self.source.ia, OLD)

    def test_nothing_usable_goes_to_archive_today(self):
        self.run_process([OLD], {OLD: BAD}, save=RuntimeError("存不了"))
        self.assertEqual(self.source.ia, "")
        self.at.assert_called_once()

    def test_fresh_skips_old(self):
        self.run_process([OLD], {OLD: OK, NEW: OK}, fresh=True)
        self.assertEqual(self.source.ia, NEW)


if __name__ == "__main__":
    unittest.main()
