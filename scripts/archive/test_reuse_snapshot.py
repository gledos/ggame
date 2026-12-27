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
    def run_process(self, existing, verdicts, save=NEW, **options):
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
              patch.object(archive, "fetch", side_effect=lambda url, *a, **k: (raw[url].encode(), "text/html")),
              patch.object(archive, "verify", side_effect=lambda body, snap, *a: verdicts[snap.decode()])):
            archive.process(self.source, {"IA_ACCESS_KEY": "x"}, MagicMock(), False, **options)

    def test_good_old_snapshot_is_reused(self):
        self.run_process([OLD], {OLD: OK})
        self.assertEqual(self.source.ia, OLD)
        self.save.assert_not_called()
        self.at.assert_not_called()

    def test_second_old_snapshot(self):
        self.run_process([OLD, OLDER], {OLD: BAD, OLDER: OK})
        self.assertEqual(self.source.ia, OLDER)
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
