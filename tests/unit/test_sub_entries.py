"""子条目卡片（{{ sub_entries }}）的写法：列的是自己的文件夹，每张卡片都有 teaser，相关链接不再重复列。"""
import re
import unittest

import markdown

from category_listing import SUB_ENTRIES, ListingExtension, listed_entries, render_sub_entries
from wiki_content import DOCS, read_meta

TEASER = 40  # 卡片只显示两行，再长会被截断


def parents():
    for path in DOCS.rglob("index.md"):
        text = path.read_text(encoding="utf-8")
        for found in map(SUB_ENTRIES.match, text.splitlines()):
            if found:
                yield path, text, found[1]


class SubEntriesTest(unittest.TestCase):
    def test_pages(self):
        pages = list(parents())
        self.assertTrue(pages)
        for path, text, name in pages:
            with self.subTest(page=name):
                self.assertEqual(DOCS / name, path.parent, "只能列自己所在的文件夹")
                related = text.partition("相关链接")[2].partition("\n[^")[0]
                for child, meta in listed_entries(name):
                    if child == path:
                        continue
                    teaser = str(meta.get("teaser") or "")
                    self.assertTrue(teaser, f"{child.name} 没有 teaser")
                    # 两个半角字符算一个字
                    width = sum(.5 if ord(char) < 0x2000 else 1 for char in teaser)
                    self.assertLessEqual(width, TEASER, f"{child.name} 的 teaser 太长")
                    self.assertNotRegex(related, rf"(?m)^> \+   \[[^\]]+\]\({re.escape(child.relative_to(path.parent).as_posix())}\)$",
                                        f"{child.name} 已有卡片，相关链接里不用再列")

    def test_teaser_only_where_used(self):
        """teaser 只在卡片上显示，父级页面没用卡片时写了也没有用。"""
        used = {path.parent for path, _, _ in parents()}
        for path in DOCS.rglob("*.md"):
            if (read_meta(path) or {}).get("teaser"):
                self.assertTrue(used & set(path.parents), f"{path.relative_to(DOCS)} 的 teaser 没有地方显示")

    def test_code_block(self):
        """代码块里的标记是示例，不换成卡片；代码块后面的照常换。"""
        mark = "{{ sub_entries company/Apple }}"
        html = markdown.markdown(f"```markdown\n{mark}\n```\n\n{mark}", extensions=["fenced_code", ListingExtension()])
        self.assertIn(f"{mark}\n</code>", html)
        self.assertEqual(html.count("gg-sub-entries"), 1)

    def test_wrong_folder(self):
        with self.assertRaisesRegex(ValueError, "找不到"):
            render_sub_entries("company/没有这个文件夹")


if __name__ == "__main__":
    unittest.main()
