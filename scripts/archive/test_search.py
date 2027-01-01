# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "pypdfium2>=4.30", "opencc>=1.1", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""本地检索：认词、认网址、提取文字、合并和摘句。离线运行：uv run scripts/archive/test_search.py"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import library
import search
from library import Hit


def pdf(*pages: str) -> bytes:
    """只有英文字的小 PDF，每个参数一页。"""
    count = len(pages)
    objects = ["<< /Type /Catalog /Pages 2 0 R >>",
               f"<< /Type /Pages /Count {count} /Kids [{' '.join(f'{4 + 2 * i} 0 R' for i in range(count))}] >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, text in enumerate(pages):
        draw = f"BT /F1 12 Tf 50 700 Td ({text}) Tj ET"
        objects += [f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 800] /Contents {5 + 2 * i} 0 R /Resources << /Font << /F1 3 0 R >> >> >>",
                    f"<< /Length {len(draw)} >>\nstream\n{draw}\nendstream"]
    out, places = "%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        places.append(len(out))
        out += f"{number} 0 obj\n{body}\nendobj\n"
    table = "".join(f"{place:010} 00000 n \n" for place in places)
    return (f"{out}xref\n0 {len(objects) + 1}\n0000000000 65535 f \n{table}"
            f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{len(out)}\n%%EOF").encode()


class Words(unittest.TestCase):
    def test_groups(self):
        groups = search.parse(["网络软件 约谈", "下架|Removed"])
        self.assertEqual(len(groups), 3)
        self.assertLessEqual({"网络软件", "網路軟體"}, set(groups[0]))
        self.assertLessEqual({"下架", "removed"}, set(groups[2]))
        self.assertIn("约谈", search.parse(["約談"])[0])
        self.assertEqual(search.parse(['"App Store" 审核'])[0], ["app store"])
        self.assertEqual(search.parse([" ", "|"]), [])
        self.assertRaises(SystemExit, search.parse, ['"App'])

    def test_same_url(self):
        for url in ("https://www.example.org/a/", "http://example.org/a#top", "https://web.archive.org/web/20200101000000/https://example.org/a",
                    "https://archive.today/2020.01.01-000000/https://example.org/a"):
            self.assertEqual(library.same(url), "example.org/a")
        self.assertNotEqual(library.same("https://example.org/a?id=1"), library.same("https://example.org/a?id=2"))
        self.assertEqual(library.same("https://example.org/%E7%94%B2"), "example.org/甲")

    def test_citations(self):
        cited = library.citations({"game/甲": "[^a]: 《[题](https://example.org/a_(b))》, [存](https://web.archive.org/web/20200101000000/https://example.org/c)"})
        self.assertEqual(cited, {"example.org/a_(b)": {"game/甲"}, "example.org/c": {"game/甲"}})


class Text(unittest.TestCase):
    def test_header(self):
        self.assertEqual(library.header("URL https://a.cn/1\nTITLE 题\nDATE 2022-02-01\n正文"), ("https://a.cn/1", "题", "2022-02-01"))
        self.assertEqual(library.header('{"o": "https://a.cn/2", "l": "x", "t": "题"}\n\n正文'), ("https://a.cn/2", "题", ""))
        self.assertEqual(library.header("https://a.cn/3\n正文")[0], "https://a.cn/3")
        self.assertEqual(library.header("正文，见 https://a.cn/4"), ("", "", ""))

    def test_snippets(self):
        text = "URL https://a.cn\nTITLE 约谈网信办\n约谈{a:b;c:d;}" + "无" * 300 + "电话 13800138000，网信办约谈了公司" + "无" * 300
        got = search.snippets(text, search.parse(["网信办 约谈"]), 20, 1)
        self.assertEqual(len(got), 1)
        self.assertIn("〔号码〕，网信办约谈了公司", got[0])
        self.assertTrue(search.snippets("无关\f第二页 约谈", search.parse(["约谈"]), 4)[0].startswith("第 2 页："))

    def test_merge(self):
        groups = search.parse(["约谈"])
        out = search.merge([Hit(Path("a.txt"), "handoff", "约谈", "https://web.archive.org/web/20200101000000/http://a.cn/1", "旧题", pages={"game/甲"}),
                            Hit(Path("b.html"), "zotero", "约谈约谈", "https://a.cn/1", "约谈", "2020-01-01", "K"),
                            Hit(Path("c.txt"), "handoff", "约谈"), Hit(Path("d.txt"), "handoff", "约谈")], {"a.cn/1": {"game/乙"}}, groups)
        self.assertEqual(len(out), 3)  # 没有网址的各算一条
        self.assertEqual((out[0].title, out[0].date, out[0].keys, out[0].pages, len(out[0].hits)), ("约谈", "2020-01-01", ["K"], {"game/甲", "game/乙"}, 2))


class Run(unittest.TestCase):
    def setUp(self):
        self.top = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.base = self.top / "条目质量"
        shots = self.base / "依据" / "一批-快照文本"
        shots.mkdir(parents=True)
        (self.base / "工作区").mkdir()
        (shots / "report.pdf").write_bytes(pdf("cover", "removed from store"))
        (shots / "broken.pdf").write_bytes(b"<html>removed</html>")
        (shots / "n.txt").write_text("URL https://a.cn/1\nTITLE 新闻\nit was removed", encoding="utf-8")
        (shots / "n.html").write_text("removed", encoding="utf-8")
        (shots / "x.坏页.html").write_text("removed", encoding="utf-8")
        (self.base / "依据" / "一批.json").write_text(json.dumps([{"page": "game/甲.md", "text": "句", "ev": [["n", "removed"]]}]), encoding="utf-8")
        for name, value in {"TEXTS": self.top / "texts", "ZOTERO": self.top / "none", "handoff": lambda: self.base,
                            "pages": lambda: {"game/乙": "removed 了"}}.items():
            self.enterContext(patch.object(library, name, value))
        self.load = self.enterContext(patch.object(library.zotero_cache, "load", return_value=({}, {})))

    def run_main(self, *args):
        with patch("sys.argv", ["search.py", *args]), contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(search.main(), 0)
        return out.getvalue()

    def test_everything(self):
        out = self.run_main("removed")
        self.assertIn("# 条目：1 页", out)
        self.assertIn("# 来源：2 条", out)
        self.assertIn("页面：game/甲", out)
        self.assertIn("第 2 页：", out)
        self.assertIn("有 1 个文件读不出文字", out)
        self.assertIn("# 来源：1 条", self.run_main("removed", "--page", "docs/game/甲.md"))
        self.assertEqual(self.run_main("--unread").strip(), str(self.base / "依据" / "一批-快照文本" / "broken.pdf"))

    def test_extracted_once(self):
        self.run_main("removed")
        with patch.object(library, "ProcessPoolExecutor", side_effect=AssertionError("不该再提取")):
            self.run_main("removed")

    def test_similar_skips_what_is_listed(self):
        rows = [Hit(Path("n.html"), "handoff", "一样的", "https://a.cn/1", "新闻"), Hit(self.base / "依据" / "一批-快照文本" / "m.txt", "handoff", "电话 13800138000", "https://a.cn/2", "别的说法")]
        rows[0].path = self.base / "依据" / "一批-快照文本" / "n.txt"
        with patch.object(search, "similar", return_value=rows):
            out = self.run_main("removed", "--similar", "被商店拿掉").split("# 意思相近")[1]
            self.assertNotIn("a.cn/1", out)
            self.assertIn("别的说法", out)
            self.assertIn("〔号码〕", out)
            alone = self.run_main("--similar", "被商店拿掉")
        self.assertIn("a.cn/1", alone)
        self.assertNotIn("# 条目", alone)

    def test_similar_ranks_everything_when_filtered(self):
        with patch.object(search, "similar", return_value=[]) as ask:
            for args, all_of_them in (([], False), (["--page", "game/甲"], True), (["--in", "zotero"], True)):
                self.run_main("--similar", "被商店拿掉", *args)
                self.assertEqual(ask.call_args.args[1] > 1000, all_of_them, args)

    def test_zotero_titles_and_pages(self):
        self.load.return_value = ({"K": {"title": "Removed game", "url": "https://a.cn/9", "collections": ["C"]}, "F": {"parentItem": "K", "title": "removed"}},
                                  {"C": ["甲", "G"], "G": ["game", "R"], "R": ["ggame_mac", ""]})
        out = self.run_main("removed", "--in", "zotero")
        self.assertIn("# 来源：1 条", out)
        self.assertIn("页面：game/甲　Zotero：K", out)
        self.assertIn("只有标题对得上", out)


class Extract(unittest.TestCase):
    def read(self, body: str, url: str = "") -> str:
        with tempfile.NamedTemporaryFile(suffix=".html") as file:
            Path(file.name).write_text(f"<html><head><title>题</title></head><body>{body}</body></html>", encoding="utf-8")
            return library.extract(Path(file.name), url)

    def test_threads_keep_replies_and_articles_drop_menus(self):
        menu = "<nav><ul>" + "<li><a href=/a>菜单项目</a></li>" * 20 + "</ul></nav>"
        article = "<article><h1>题</h1>" + "<p>这是一段足够长的正文，讲的是游戏下架的经过和原因。</p>" * 8 + "</article>"
        reply = '<div class="sidebar"><a href="/u">某人</a> 回帖内容</div>'
        self.assertNotIn("菜单项目", self.read(menu + article))
        self.assertIn("回帖内容", self.read(menu + article + reply, "https://www.v2ex.com/t/1"))
        self.assertIn("回帖内容", self.read(menu + article + '<em id="authorposton1">发表</em>' + reply))
        self.assertEqual(self.read(""), "")


class Cache(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(library.zotero_cache, "FILE", Path(self.enterContext(tempfile.TemporaryDirectory())) / "a" / "items.json"))
        self.items = {"A": (1, "甲"), "B": (2, "乙")}
        self.asked = []
        self.enterContext(patch.object(library.zotero_cache, "ask", side_effect=self.ask))

    def ask(self, path):
        self.asked.append(path)
        if path.endswith("/groups"):
            return []
        if "/collections" in path:
            return {"C": 1} if "versions" in path else [] if "start=100" in path else [{"key": "C", "data": {"name": "夹", "parentCollection": False}}]
        if "versions" in path:
            return {key: version for key, (version, _) in self.items.items()}
        keys = path.split("itemKey=")[1].split(",")
        return [{"key": key, "version": self.items[key][0], "data": {"title": self.items[key][1], "abstractNote": "不存"}} for key in keys]

    def test_only_changes_are_fetched(self):
        items, folders = library.zotero_cache.load()
        self.assertEqual((items["A"], folders), ({"version": 1, "title": "甲"}, {"C": ["夹", ""]}))
        self.asked.clear()
        self.items = {"B": (3, "新乙")}
        self.assertEqual(library.zotero_cache.load()[0], {"B": {"version": 3, "title": "新乙"}})
        self.assertEqual([path.split("itemKey=")[1] for path in self.asked if "itemKey" in path], ["B"])
        with patch.object(library.zotero_cache, "ask", side_effect=OSError("没开")), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(library.zotero_cache.load()[0]["B"]["title"], "新乙")


if __name__ == "__main__":
    unittest.main()
