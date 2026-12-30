"""背景说明旁边的内容怎么标记：extensions/inline_callouts.py 的 ContextNotes。"""
import re
import unittest

import markdown

NOTE = "> [!context]- 背景说明：词\n>\n> 说明。"
INFOBOX = "> [!summary inline end]+ 名称\n>\n> 内容。"
TABLE = "| 甲 | 乙 |\n| --- | --- |\n| 1 | 2 |"


def outline(*blocks):
    """渲染后各个顶层元素的标签；g 是说明框，标题、脚注带 ! 表示排到说明框下面，框带 = 表示让出说明框的宽度。"""
    html = markdown.markdown("\n\n".join(blocks), extensions=[
        "inline_callouts", "tables", "attr_list", "footnotes", "pymdownx.blocks.details", "pymdownx.superfences", "pymdownx.quotes"],
        extension_configs={"pymdownx.quotes": {"callouts": True}})
    out, depth = [], 0
    for close, tag, attrs in re.findall(r"<(/?)([a-z][a-z0-9]*)([^>]*)>", html):
        if tag in ("img", "br", "hr"):
            continue
        if close:
            depth -= 1
            continue
        if not depth:
            mark = "!" if "data-context-clear" in attrs else "=" if "data-context-beside" in attrs else ""
            out.append(("g" if 'class="gg-context"' in attrs else tag) + mark)
        depth += 1
    return " ".join(out)


class ContextNotesTest(unittest.TestCase):
    def test_note_after_last_paragraph_moves_before_it(self):
        self.assertEqual(outline("一句。", NOTE, "## 标题", "+   项"), "g p h2 ul")
        self.assertEqual(outline("前一段。", "一句。", NOTE), "p g p")
        self.assertEqual(outline("一句。[^a]", NOTE, "[^a]: 来源"), "g p div!")
        self.assertEqual(outline("一句。", NOTE, "```\n代码\n```"), "g p div")

    def test_note_stays_when_text_or_box_follows(self):
        self.assertEqual(outline("一句。", NOTE, "下一段。"), "p g p")
        self.assertEqual(outline("一句。", NOTE, "> [!quote]+ 引文\n>\n> 内容。"), "p g details=")
        self.assertEqual(outline("## 标题", NOTE, TABLE), "h2 g table=")

    def test_crosses_one_heading_before_text(self):
        self.assertEqual(outline(NOTE, "一句。", "## 二", "一句。", "## 三", "一句。"), "g p h2 p h2! p")
        self.assertEqual(outline(NOTE, "一句。", "## 二", "### 三", "一句。", "### 四"), "g p h2 h3 p h3!")
        self.assertEqual(outline(NOTE, "一句。", "## 二", "一句：", "> [!quote]+ 引文\n>\n> 内容。"), "g p h2 p details=")

    def test_heading_clears_before_table_or_own_note(self):
        self.assertEqual(outline(NOTE, "一句。", "## 二", TABLE), "g p h2! table")
        self.assertEqual(outline(NOTE, "一句。", "## 二", NOTE, "一句。"), "g p h2! g p")
        self.assertEqual(outline(NOTE, "一句。", "## 二", INFOBOX, "一句。"), "g p h2! details p")


if __name__ == "__main__":
    unittest.main()
