# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""eco 开关和待存档清单。离线运行：uv run scripts/archive/test_deferred.py"""
import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import batch
import box
import deferred
import verify
from verify import eco  # 在上一级文件夹，由 verify 加进路径

IA = "[Internet Archive](https://web.archive.org/web/20261230000000/https://a.org/x_(1))"
AT = '[Archive Today](https://archive.today/2026.12.30-000000/https://a.org/x_(1) "https://archive.today/AbCdE")'
PAGE = """---
title: "友加"
---

正文[^x1]。

> +   作者, 《[丙](https://c.org/)》, 站.（参照 2026-12-29）

[^x1]: 改过的作者, 《[甲](https://a.org/x_(1))》, 站.（参照 2026-12-29）附言：无法保存到 Internet Archive 或 Archive Today。

[^logo]: 《[甲](https://a.org/x_(1))》, 站.（参照 2026-12-29, [Telegram 转存](https://t.me/ggame_archive/1)）

[^b]: 《[乙](https://b.org/)》, 站.（参照 2026-12-29）
"""
LIST = """# 待存档

共 3 条，都是新来源。

## 软件／友加

+   [^b] https://b.org/ — 新来源，优先级一般
+   [^x1] https://a.org/x_(1) — 新来源；已存 Zotero（ABC）
+   [^logo] **优先** https://a.org/x_(1) — 图标 `--fresh`
+   相关链接 https://c.org/ — 新来源

## 软件／index

+   无
"""


class Eco(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.state = Path(folder) / "a/eco"
        self.enterContext(patch.object(eco, "STATE", self.state))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(contextlib.redirect_stderr(io.StringIO()))

    def run_eco(self, *args):
        with patch.object(eco.sys, "argv", ["eco.py", *args]):
            eco.main()

    def test_off_until_switched_on(self):
        self.assertFalse(eco.enabled())
        self.run_eco("on")
        self.assertTrue(eco.enabled())
        self.run_eco()
        self.assertTrue(eco.enabled())  # 查看不会改
        self.run_eco("off")
        self.assertFalse(eco.enabled())

    def test_ask_follows_the_switch(self):
        with patch.object(eco.os, "execvp") as run:
            with self.assertRaises(SystemExit) as stop:
                eco.ask(["-i", "a.png", "问"])
            self.assertEqual((stop.exception.code, run.called), (3, False))
            self.run_eco("on")
            eco.ask(["-i", "a.png", "问"])
            self.assertEqual(run.call_args[0][1], ["qwen4-ask", "-i", "a.png", "问"])

    def test_archive_does_not_contact_the_service_when_off(self):
        settings = {"QWEN_BASE": "http://x", "QWEN_MODEL": "m"}
        with patch.object(verify.LOCAL, "open") as call:
            call.return_value.__enter__.return_value.status = 200
            self.assertFalse(verify.Qwen(settings).available())
            self.assertFalse(call.called)
            self.run_eco("on")
            self.assertTrue(verify.Qwen(settings).available())


class Deferred(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder)
        Path("docs/software").mkdir(parents=True)
        Path("docs/software/index.md").write_text("---\ntitle: 软件\n---\n", encoding="utf-8")
        self.page = Path("docs/software/友加.md")
        self.page.write_text(PAGE, encoding="utf-8")
        self.list = Path("待存档.md")
        self.list.write_text(LIST, encoding="utf-8")

    def test_list(self):
        jobs, problems = deferred.read([self.list])
        self.assertEqual(problems, [])
        self.assertEqual([(job.url, job.urgent, job.labels, job.rest) for job in jobs], [
            ("https://a.org/x_(1)", True, ["[^x1]", "[^logo]"], "'https://a.org/x_(1)' --fresh"),  # 同一网址只存一次
            ("https://b.org/", False, ["[^b]"], "https://b.org/"),
            ("https://c.org/", False, ["相关链接"], "https://c.org/ --related")])
        self.assertEqual(len({job.key for job in jobs}), 3)

    def test_page_names(self):
        for name in ("软件／友加", "软件/友加", "software/友加", "docs/software/友加.md", "`docs/software/友加.md`"):
            self.assertEqual(deferred.find_page(name), "docs/software/友加.md", name)
        for name in ("软件", "软件／首页", "软件／index"):
            self.assertEqual(deferred.find_page(name), "docs/software/index.md", name)
        self.assertEqual(deferred.find_page("软件／没有"), "")

    def test_nothing_is_archived_when_a_line_is_unclear(self):
        self.list.write_text("## 软件／没有\n+   [^a] https://a.org/\n## 软件／友加\n+   https://b.org/\n+   [^zz] https://b.org/\n", encoding="utf-8")
        with patch.object(batch, "archive") as call, patch.object(batch.sys, "argv", ["batch.py", "--list", str(self.list)]), \
                self.assertRaises(SystemExit) as stop:
            batch.main()
        self.assertFalse(call.called)
        for part in ("待存档.md:2", "待存档.md:4", "没有脚注 [^zz]"):
            self.assertIn(part, str(stop.exception.code))

    def test_fill_only_adds_links(self):
        made = f"[^x1]: 《[甲](https://a.org/x_(1))》, 站.（参照 2026-12-30, {IA}, {AT}）"
        self.assertEqual(deferred.fill(self.page, "[^x1]", made, [IA, AT]), deferred.FILLED)
        self.assertEqual(deferred.fill(self.page, "[^logo]", made, [IA, AT]), deferred.FILLED)
        text = self.page.read_text(encoding="utf-8")
        self.assertIn(f"[^x1]: 改过的作者, 《[甲](https://a.org/x_(1))》, 站.（参照 2026-12-29, {IA}, {AT}）\n", text)
        self.assertIn(f"（参照 2026-12-29, {IA}, {AT}, [Telegram 转存](https://t.me/ggame_archive/1)）\n", text)
        self.assertEqual(deferred.fill(self.page, "[^x1]", made, [IA]), deferred.ALREADY)
        self.assertEqual(self.page.read_text(encoding="utf-8"), text)
        self.assertIn("找不到", deferred.fill(self.page, "[^b]", made, [IA]))
        self.assertIn("没有存下", deferred.fill(self.page, "[^b]", "[^b]: 《[乙](https://b.org/)》.（参照 2026-12-30）", []))

    def test_links_come_from_this_run_not_from_the_printed_footnote(self):
        old = IA.replace("2026", "2021")
        printed = f"[^x1]: 《[甲](https://a.org/x_(1))》, 站.（参照 2026-12-29, {old}）"
        self.assertEqual(deferred.saved(f"  这次存下：{IA}, {AT}\n  这次存下：{old}\n{printed}", printed, "[^logo]"), [IA, AT])
        self.assertEqual(deferred.saved(f"  这次存下：（无）\n{printed}", printed, "[^x1]"), [])  # 没存成就不填
        # 以前的日志没有「这次存下」，打印的就是要补的那条时才用
        self.assertEqual(deferred.saved(printed, printed, "[^x1]"), [old])
        self.assertEqual(deferred.saved(printed, printed, "[^logo]"), [])

    def test_two_footnotes_citing_different_versions(self):
        """同一网址，一条引旧版、一条引现行版：现行版那条得到这次的快照，旧版那条不碰。"""
        old = "[^old]: 《[声明](https://d.org/)》, 站, 2021-07-02.（参照 2026-12-29）"
        now = "[^now]: 《[声明](https://d.org/)》, 站, 2026-12-23.（参照 2026-12-29）"
        self.page.write_text(f"{PAGE}\n{old}\n\n{now}\n", encoding="utf-8")
        self.list.write_text("## 软件／友加\n+   [^old] https://d.org/\n+   [^now] https://d.org/\n", encoding="utf-8")
        [job] = deferred.read([self.list])[0]
        self.assertEqual(job.rest, "https://d.org/ --since 2026-12-23")

        def run(command, stdout, **_options):
            stdout.write(f"  这次存下：{IA}\n{old}\n")
            return subprocess.CompletedProcess([], 0)

        out = io.StringIO()
        with patch.object(batch.subprocess, "run", side_effect=run), patch.object(batch.channel_queue, "every", return_value=[]), \
                contextlib.redirect_stdout(out), patch.object(batch.sys, "argv", ["batch.py", "--list", str(self.list)]):
            batch.main()
        text = self.page.read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.assertIn(now.replace("2026-12-29）", f"2026-12-29, {IA}）"), text)
        self.assertIn("[^old]：这条引的是 2021-07-02 的内容", out.getvalue())

    def test_batch_archives_the_list_and_resumes_after_a_captcha(self):
        waiting = {"https://c.org/"}

        def run(command, stdout, **_options):
            url = next(part for part in command if part.startswith("http"))
            if url in waiting:
                return subprocess.CompletedProcess([], 3)
            prefix = "> +   " if "--related" in command else "[^new]: "
            stdout.write("  Internet Archive：x（正文覆盖 50%，需要人工看一下）\n"
                         f"  这次存下：[Internet Archive](https://web.archive.org/web/1/{url})\n"
                         f"{prefix}《[题]({url})》.（参照 2026-12-30）\n")
            return subprocess.CompletedProcess([], 0)

        out = io.StringIO()
        with patch.object(batch.subprocess, "run", side_effect=run) as call, patch.object(box, "wait"), \
                patch.object(batch.channel_queue, "every", return_value=[]), contextlib.redirect_stdout(out):
            with patch.object(batch.sys, "argv", ["batch.py", "--list", str(self.list)]), self.assertRaises(SystemExit) as stop:
                batch.main()
            self.assertEqual((stop.exception.code, call.call_count), (3, 3))
            self.assertIn("⚠️", out.getvalue())
            waiting.clear()
            with patch.object(batch.sys, "argv", ["batch.py", "--wait", "--list", str(self.list)]):
                batch.main()
            self.assertEqual(call.call_count, 4)  # 只重跑没存的那条
        self.assertEqual(self.page.read_text(encoding="utf-8").count("[Internet Archive]("), 4)


if __name__ == "__main__":
    unittest.main()
