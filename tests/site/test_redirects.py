"""独立检查最终的 Cloudflare 路由和正文入链报告。"""
import csv
from pathlib import Path
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]


class PublishedLinks(unittest.TestCase):
    def test_static_rules(self):
        lines = (ROOT / "site/_redirects").read_text(encoding="utf-8").splitlines()
        rules = {}
        for line in lines:
            if not line.startswith("/"):
                continue
            source, target, code = line.split()
            self.assertNotIn(source, rules)
            self.assertEqual(code, "200" if source == "/" else "301")
            rules[source] = unquote(target)
        decoded = {unquote(old): new for old, new in rules.items()}
        self.assertEqual(decoded["/company/Google/Gmail.html"], "/company/Google/index.html#gmail")
        self.assertEqual(decoded["/catch_the_wind/《版号新增注意事项》.html"],
                         "/censorship/游戏审查要求笔记/版号新增注意事项.html")
        self.assertEqual(decoded["/src/research/2021网络游戏管理讲话内容.pdf"],
                         "https://media.gledos.science/ggame/research/2021网络游戏管理讲话内容.pdf")
        for target in decoded.values():
            if target.startswith("/"):
                path = target.partition("#")[0]
                self.assertNotIn(path, decoded)
                self.assertTrue((ROOT / "site" / path[1:]).is_file(), path)
            else:
                self.assertTrue(target.startswith("https://media.gledos.science/ggame/"))

    def test_report(self):
        with (ROOT / ".cache/inlinks.csv").open(encoding="utf-8-sig") as file:
            rows = list(csv.reader(file))[1:]
        self.assertTrue(rows)
        pages = {path for path, _, _ in rows}
        self.assertNotIn("game/index.html", pages)
        self.assertIn("game/炉石传说.html", pages)
        for path, count, links in rows:
            sources = set(links.split(" | ")) if links else set()
            self.assertNotIn(path, sources)
            self.assertTrue(sources <= pages)
            self.assertEqual(len(sources), int(count))

        with (ROOT / ".cache/no-inlinks.csv").open(encoding="utf-8-sig") as file:
            missing = list(csv.reader(file))[1:]
        self.assertEqual([path for _, path, _ in missing], sorted(path for path, n, _ in rows if n == "0"))
        for section, path, url in missing:
            self.assertEqual(section, path.split("/")[0])
            self.assertEqual(unquote(url), "https://ggame.gledos.science/" + path)
