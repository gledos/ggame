"""交稿检查里「旧说法」和「依据」的判断。例子都是编的。"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from editorial import compare, evidence

SCRIPTS = Path(compare.__file__).resolve().parent
FRONT = "---\ntitle: 例子\ndescription: \"{}\"\n---\n\n"
IA = "https://web.archive.org/web/20220303012436/https://example.com/"


def lost(before, after):
    return [gone for _, gone in compare.lost_claims(FRONT.format("一款例子软件。") + before, FRONT.format("一款例子软件。") + after)]


class LostClaimsTest(unittest.TestCase):
    def test_reworded_sentence_is_quiet(self):
        self.assertEqual(lost("2020年，软件从应用商店下架。[^a]", "软件在 2020年 从应用商店下架。[^b]"), [])

    def test_dropped_clause(self):
        self.assertEqual(lost("用户的账号被封，厂商没有报警。", "用户的账号被封。"), ["厂商没有报警"])

    def test_weakened_word(self):
        self.assertEqual(lost("从六月起，这个网站的图片域名和首页都被 GFW 封锁。", "从六月起，这个网站的图片域名和首页都打不开。"), ["GFW、封锁"])

    def test_claim_left_only_in_summary(self):
        before = FRONT.format("官网被封锁。") + "官网被封锁。"
        after = FRONT.format("官网被封锁。") + "官网打不开。"
        self.assertEqual([gone for _, gone in compare.lost_claims(before, after)], ["封锁"])

    def test_quote_and_version(self):
        self.assertEqual(lost("负责人说「我们要改进一些功能」。", "负责人说要改功能，要改进。"), ["我们要改进一些功能"])
        self.assertEqual(lost("已通过等保 2.0 评定。", "已通过等保评定。"), ["2.0"])

    def test_other_checks_cover_quotes_tables_and_links(self):
        before = "> 很长的一段引文\n\n| 平台 | 某某系统 |\n\n+   [相关文章](https://example.com/)\n\n<!-- 待写的内容 -->\n"
        self.assertEqual(lost(before, "正文。"), [])

    def test_footnote_remark_but_not_author(self):
        source = f"《[标题]({IA})》, 某网站, 2022-03-03. (参照 2022-03-03)."
        self.assertEqual(lost("[^a]: 张三, 李四, " + source, "[^a]: " + source), [])
        self.assertEqual(lost("[^a]: 某机构伪造的证书，详见 张三, " + source, "[^a]: 张三, " + source), ["脚注里的说明：某机构伪造的证书，"])


class NumbersTest(unittest.TestCase):
    def test_forms(self):
        for text, number in (("on Feb 9", "2"), ("Sept. 1", "9"), ("二〇二二年", "2022"), ("二十三日", "23"), ("十月", "10"),
                             ("两次", "2"), ("20220303", "3"), ("1,500 users", "1500"), ("2005-03-07", "7")):
            with self.subTest(text=text):
                self.assertIn(number, evidence.numbers(text))

    def test_neighbouring_quotes_do_not_join(self):
        self.assertNotIn("153", evidence.numbers("07-15\n3月"))
        self.assertNotIn("3", evidence.numbers("the market"))


class EvidenceTest(unittest.TestCase):
    def report(self, entries, now, before="", files=None):
        with tempfile.TemporaryDirectory() as folder:
            for name, text in (files or {}).items():
                Path(folder, name + ".txt").write_text(text, encoding="utf-8")
            listing = Path(folder, "依据.json")
            listing.write_text(json.dumps(entries), encoding="utf-8")
            checker, out = evidence.Evidence(str(listing), [folder]), StringIO()
            with redirect_stdout(out):
                for e in checker.entries:
                    checker.sentence(e, now)
                checker.page("a/b", now, before)
        return out.getvalue()

    def test_supported_sentence(self):
        e = {"page": "a/b", "text": "软件在 2022年3月 上架。", "ev": [["x-20220303012436", "The app launched"]]}
        self.assertEqual(self.report([e], "软件在 2022年3月 上架。[^a]", files={"x-20220303012436": "The app launched"}), "")

    def test_unregistered_sentence(self):
        out = self.report([], "这一句话没有写出处。\n\n这一句话有脚注。[^a]\n")
        self.assertIn("没有脚注，也没登记依据\n    这一句话没有写出处。", out)
        self.assertNotIn("有脚注。", out)    # 太短的不查
        self.assertIn("旧稿原句", self.report([], "这一句话没有写出处。", "这一句话没有写出处。"))

    def test_unregistered_sentence_beside_a_footnote(self):
        now = "软件在 2022年3月 上架应用商店。[^a] 另一款软件没有停用下载功能。\n\n+   第三款软件也停用了下载功能。[^a]\n\n> 引文里的句子不用登记依据。[^a]\n"
        e = {"page": "a/b", "text": "软件在 2022年3月 上架", "ev": [["x-20220303012436", "The app launched"]]}
        files = {"x-20220303012436": "The app launched"}
        out = self.report([e], now, files=files)
        self.assertEqual(out.count("段落有脚注，这句却没登记依据"), 2)
        self.assertIn("另一款软件没有停用下载功能。", out)
        self.assertNotIn("引文里", out)
        self.assertEqual(self.report([e], now, now, files), "")    # 旧稿原有的不列

    def test_reference_date_needs_a_cited_snapshot(self):
        line = f"[^a]: 张三, *[标题](https://example.com/)*, 某网站, 2022-03-03.（参照 {{}}, [Internet Archive]({IA})）"
        old, new = line.format("2022-03-08"), line.format("2026-12-29")
        self.assertEqual(self.report([], old, old), "")
        self.assertIn("[^a] 参照日期 2022-03-08 改成 2026-12-29", self.report([], new, old))
        cited = {"page": "a/b", "text": "标题", "ev": [["home", "正文"]]}
        self.assertEqual(self.report([cited], new, old, {"home": f"URL {IA}\n正文"}), "")

    def test_old_claims_are_not_sentences(self):
        self.assertEqual(self.report([{"page": "a/b", "old": "旧句", "why": "移到另一页"}], ""), "")


class CheckCommandTest(unittest.TestCase):
    """在临时仓库里跑整条命令。"""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.page = self.root / "docs/a/b.md"
        self.page.parent.mkdir(parents=True)
        self.page.write_text(FRONT.format("例子。") + "官网被 GFW 封锁，厂商没有回应。\n", encoding="utf-8")
        (self.root / "mkdocs.yml").write_text("plugins: []\n", encoding="utf-8")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-qm", "旧稿")
        self.page.write_text(FRONT.format("例子。") + "官网打不开。[^a]\n\n[^a]: 某网站.\n", encoding="utf-8")
        (self.root / "快照").mkdir()
        (self.root / "快照/s.txt").write_text("官网打不开", encoding="utf-8")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=self.root, check=True)

    def check(self, *args, entries=()):
        listing = self.root / "依据.json"
        listing.write_text(json.dumps([{"page": "a/b", "text": "官网打不开。", "ev": [["s", "官网打不开"]]}, *entries]), encoding="utf-8")
        run = subprocess.run([sys.executable, SCRIPTS / "check.py", "HEAD", "--evidence", listing, *args],
                             cwd=self.root, capture_output=True, text=True)
        return run.stdout + run.stderr

    def test_lost_claim_until_its_fate_is_written(self):
        self.assertIn("旧说法：1 处要看", self.check("快照"))
        self.assertIn("旧说法：1 处要看", self.check("快照", entries=[{"page": "a/b", "old": "官网", "why": "太短"}]))
        out = self.check("快照", entries=[{"page": "a/b", "old": "官网被 GFW 封锁", "why": "移到另一页"}])
        self.assertIn("旧说法：0 处要看", out)
        self.assertIn("机器核对：1 句，1 条摘句，0 处要看", out)

    def test_brief_names_both_versions_and_lost_claims(self):
        out = self.check("快照", "--brief", "b")
        self.assertIn(str(self.page.resolve()), out)
        self.assertRegex(out, r"show [0-9a-f]{10}:docs/a/b\.md")
        self.assertIn("厂商没有回应", out)
        self.assertNotIn("########", out)
        command = next(line.strip() for line in out.splitlines() if " --old " in line)
        listed = subprocess.run(["sh", "-c", command], capture_output=True, text=True).stdout
        self.assertIn("官网被 GFW 封锁，厂商没有回应。", listed)

    def test_new_page_needs_no_git_add(self):
        new = self.root / "docs/a/新页.md"
        new.write_text(FRONT.format("新页。") + "正文。\n", encoding="utf-8")
        entry = [{"page": "a/新页", "text": "正文。", "ev": []}]
        out = self.check("快照", "--brief", "新页", entries=entry)
        self.assertIn(str(new.resolve()), out)
        self.assertNotIn("页面不在了", out)
        self.assertIn("2 files changed", self.check("快照", entries=entry))
        status = subprocess.run(["git", "-c", "core.quotepath=off", "status", "--porcelain", "docs"], cwd=self.root, capture_output=True, text=True).stdout
        self.assertIn("?? docs/a/新页.md", status)    # 真正的索引没动

    def test_cards_wait_for_a_sentence(self):
        cards = [{"page": "a/b", "who": "厂商", "limit": "当时", "ev": [["s", quote]]} for quote in ("官网打不开", "快照里没有的话")]
        out = self.check("快照", entries=cards)
        self.assertIn("摘句不在快照 s：快照里没有的话", out)
        self.assertIn("备料：2 条没写进正文", out)
        self.assertIn("机器核对：1 句", out)
        self.assertIn("a/b", self.check("快照", "--brief", entries=cards))

    def test_brief_prefers_the_exact_page_name(self):
        for name in ("阿里云", "阿里云盘"):
            (self.root / f"docs/a/{name}.md").write_text(FRONT.format(name) + "正文。\n", encoding="utf-8")
        self.git("add", "-A")
        both = [{"page": f"a/{n}", "text": "正文。", "ev": []} for n in ("阿里云", "阿里云盘")]
        self.assertNotIn("a/阿里云盘", self.check("快照", "--brief", "阿里云", entries=both))
        self.assertIn("a/阿里云盘", self.check("快照", "--brief", "阿里", entries=both))  # 没有同名的页才按包含的字找

    def test_old_draft_is_listed_sentence_by_sentence(self):
        self.page.write_text(FRONT.format("例子。") + "一句。两句，没有完。<!-- 注释 -->\n\n> 引文在这里。[^a]\n\n| 项目 | 内容 |\n| --- | --- |\n\n[^a]: 某网站.\n", encoding="utf-8")
        self.git("commit", "-qam", "另一份旧稿")
        self.page.write_text(FRONT.format("例子。") + "改过的一句。\n", encoding="utf-8")
        out = self.check("快照", "--old", "a/b")
        self.assertIn("## a/b（5 句）", out)
        for sentence in ("摘要：例子。", "一句。", "两句，没有完。", "引文在这里。"):
            self.assertIn(f"  {sentence} → ", out)
        for absent in ("改过的一句", "注释", "某网站", "[^a]"):
            self.assertNotIn(absent, out)
        self.assertIn("起点里没有这些页：没有这页", self.check("快照", "--old", "b", "没有这页"))

    def test_brackets_in_code_are_not_footnotes(self):
        (self.root / "docs/mkdocs").mkdir()
        (self.root / "docs/mkdocs/元数据侧边栏.md").write_text("", encoding="utf-8")  # 写法检查要读它
        self.page.write_text(FRONT.format("例子。") + "正则 `[^;]` 和 ``a`[^b]``。\n\n```js\n/[^,]+/\n```\n\n官网打不开。[^a]\n\n[^a]: 某网站.\n", encoding="utf-8")
        out = self.check("快照")
        self.assertNotIn("Traceback", out)
        self.assertNotIn("脚注没有定义", out)
        self.page.write_text(FRONT.format("例子。") + "用 `代码` 打不开。[^c] 再用 `代码`。\n", encoding="utf-8")
        self.assertRegex(self.check("快照"), r"脚注没有定义.*\[\^c\]")

    def test_merged_page_follows_the_redirect(self):
        text = self.page.read_text(encoding="utf-8")
        self.page.unlink()
        self.assertIn("a/b｜页面不在了，也没有重定向", self.check("快照"))
        (self.root / "docs/a/index.md").write_text(text, encoding="utf-8")
        (self.root / "mkdocs.yml").write_text('      "a/b.md": "a/c.md"\n      "a/c.md":   "a/index.md#b"\n', encoding="utf-8")
        self.git("add", "-A")
        out = self.check("快照")
        self.assertIn("机器核对：1 句，1 条摘句，0 处要看", out)
        self.assertIn("旧说法：1 处要看", out)
        self.assertIn(str(self.root.resolve() / "docs/a/index.md") + "（已并入这页）", self.check("快照", "--brief"))

    def test_touched_but_unchanged_files_are_no_changes(self):
        """刚切换分支、合并完时，文件只有修改时间变了。"""
        self.git("checkout", "-q", "--", "docs")
        os.utime(self.page, (1, 1))
        out = self.check("快照")
        self.assertIn("docs/ 没有改动", out)
        self.assertNotIn("Traceback", out.partition("########")[0])

    def test_missing_folder_is_an_error(self):
        self.assertIn("没有这个文件或目录：没有", self.check("没有", "--brief"))


class RulesCommandTest(unittest.TestCase):
    def rules(self, *args):
        return subprocess.run([sys.executable, SCRIPTS / "rules.py", *args], cwd=SCRIPTS.parent.parent, capture_output=True, text=True)

    def test_options_add_up(self):
        alone = [self.rules(a).stdout for a in ("--新建", "--脚注", "--媒体")]
        out = self.rules("软件", "--媒体", "--新建", "--脚注").stdout
        for part in alone:
            self.assertTrue(part.strip())
            self.assertIn(part, out)
        self.assertIn(self.rules("软件").stdout.partition("\n（没有印")[0], out)
        self.assertNotIn("没有印", out)

    def test_unknown_words_stop(self):
        for args in (("软体",), ("软件", "--图片"), ("软件", "游戏"), ("软件", "--字数")):
            with self.subTest(args=args):
                self.assertNotEqual(self.rules(*args).returncode, 0)


if __name__ == "__main__":
    unittest.main()
