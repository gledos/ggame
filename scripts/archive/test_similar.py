# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "opencc>=1.1", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""按意思找的索引：切段、只算新的、列结果。用假模型，不用下载。离线运行：uv run scripts/archive/test_similar.py"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import library
import similar
from library import Hit


class Model:
    """按两个字出现的次数当向量。"""

    def __init__(self):
        self.seen = []

    def encode(self, texts, **_):
        self.seen += texts
        vectors = np.array([[text.count("猫"), text.count("狗"), 0.1] for text in texts], dtype=np.float32)
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


class Similar(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.model = Model()
        self.hits = [Hit(Path("a.html"), "zotero", "URL https://a.cn\nTITLE 甲\n" + "猫" * 30, "https://a.cn", "甲", key="K"),
                     Hit(Path("b.txt"), "handoff", "狗" * 30, "https://b.cn", "乙"), Hit(Path("c.txt"), "handoff", "狗" * 30, "https://c.cn", "同文")]
        for target, name, value in ((similar, "INDEX", folder / "x" / "i.sqlite"), (similar, "load_model", lambda: self.model),
                                    (library, "readable", lambda: self.hits), (similar, "machine_lock", lambda name: contextlib.nullcontext())):
            self.enterContext(patch.object(target, name, value))

    def test_passages(self):
        self.assertEqual(similar.passages("URL https://a.cn\nTITLE 题\n" + "正文" * 20), ["正文" * 20])
        parts = similar.passages("字" * 2000)
        self.assertEqual([len(part) for part in parts], [800, 800, 500])
        self.assertEqual(similar.passages("a{b:c;}" * 50), [])
        self.assertEqual(similar.passages(""), [])

    def test_new_text_is_added_once_and_best_comes_first(self):
        found = similar.ask("狗", 5)
        self.assertEqual([row["path"] for row in found], ["b.txt", "a.html"])  # 文字相同的只算一份
        self.assertEqual((found[1]["key"], found[1]["title"]), ("K", "甲"))
        self.model.seen.clear()
        similar.ask("猫", 1)
        self.assertEqual(self.model.seen, ["猫"])

    def test_many_new_ones_are_left_for_update(self):
        with patch.object(similar, "SOON", 1), contextlib.redirect_stderr(io.StringIO()) as said:
            self.assertEqual(similar.ask("狗", 5), [])
        self.assertIn("--update", said.getvalue())

    def test_update_removes_what_is_gone(self):
        with contextlib.redirect_stdout(io.StringIO()):
            for hits in (self.hits + [Hit(Path(f"{n}.txt"), "handoff", f"猫{n}" * 20) for n in range(3)], self.hits[:2] + [Hit(Path(f"{n}.txt"), "handoff", f"猫{n}" * 20) for n in range(2)]):
                with patch.object(library, "readable", lambda hits=hits: hits), patch("sys.argv", ["similar.py", "--update"]):
                    similar.main()
        self.assertEqual(similar.open_index().execute("SELECT count(*) FROM docs").fetchone()[0], 4)


if __name__ == "__main__":
    unittest.main()
