"""uv run --with-requirements requirements.txt python scripts/test_infobox_timeline.py"""
import itertools
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

import markdown

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extensions"))
import infobox_timeline as timeline  # noqa: E402


def render(*rows):
    source = ['<div markdown="1" class="infobox">', "", "| 名称 | 示例 |", "| --- | --- |"]
    source.extend(f"| {field} | {value} |" for field, value in rows)
    source.extend(["", "</div>", "", "[^a]: 来源", "", "[^b]: 另一来源"])
    html = markdown.markdown("\n".join(source), extensions=[
        "tables", "md_in_html", "attr_list", "footnotes", "pymdownx.mark",
        "pymdownx.critic", "infobox_timeline",
    ])
    return ET.fromstring(html.split('<div class="footnote">')[0].strip())


class TimelineTest(unittest.TestCase):
    def test_markdown(self):
        # Include combinations that Python-Markdown temporarily treats as HTML tags.
        lines = ("-", "=", "...", ":", "w")
        left = ("", "x", *lines, *("<" + line for line in lines))
        right = ("", "x", *lines, *(line + ">" for line in lines))
        for node, shape in (("2026-01-01", "C"), ("(第 8 期)", "C"), ("C()", "C"),
                            ("B(2026)", "B"), ("R(2026-03-01 15:00)", "R"), ("N()", "N"),
                            ("F(2026)", "F"), ("D(第 3 期)", "D"), ("FD(波浪线)", "FD"),
                            ("D+(2026)", "D"), ("D-(2026)", "D"), ("E(2026-01)", "E")):
            pairs = list(itertools.product(left, right))
            root = render(*[(str(i), f"{a}{node}{b}[^a][^b] [事件](https://example.com/)")
                            for i, (a, b) in enumerate(pairs)])
            for (a, b), cell in zip(pairs, root.findall(".//tbody/tr"), strict=True):
                with self.subTest(expression=a + node + b):
                    item = cell.find("td[2]/ol/li")
                    if node == "2026-01-01" and not a and not b:
                        self.assertIsNone(item)
                        continue
                    self.assertIsNotNone(item)
                    self.assertEqual(item.get("data-node"), shape)
                    self.assertEqual([s.get("data-line") for s in item.findall("span")],
                                     [x.strip("<>") for x in (a, b) if x not in ("", "x")])
                    self.assertEqual(len(item.findall("div[@class='gg-stamp']/sup")), 2)
                    self.assertEqual(item.find("div/a").text, "事件")

    def test_wave_continuity(self):
        # Read the actual relative cubic commands, including the bleed at each end.
        svg = Path(__file__).resolve().parents[1] / "docs/css/shapes/timeline-wave.svg"
        root = ET.parse(svg).getroot()
        path, = root.findall("{*}path")
        start, rest = path.get("d").strip().removeprefix("M").split("c")
        first, *quarters = rest.split("s")
        x, y = map(int, start.split())
        point = complex(x, y)
        previous = None
        crossings = []

        def cubic(a, b, c):
            nonlocal point, previous
            # For relative control points (0,a,b,c), compare the derivatives
            # at t=0 with the preceding t=1, omitting common factors 3 and 6.
            if previous is not None:
                self.assertEqual((a, b - 2*a), previous, f"join at {point}")
            previous = c - b, c - 2*b + a
            point += c
            if point.real == 16:
                crossings.append(point.imag)

        def pairs(text):
            values = iter(map(int, text.split()))
            return [complex(x, y) for x, y in zip(values, values, strict=True)]

        cubic(*pairs(first))
        for group in quarters:
            controls = iter(pairs(group))
            for b, c in zip(controls, controls, strict=True):
                cubic(previous[0], b, c)  # SVG s reflects the previous handle.
        self.assertEqual(crossings, list(range(0, 865, 36)))
        self.assertEqual(root.get("viewBox"), "0 0 32 864")

    def test_join(self):
        root = render(("事件", "2020- 甲"), ("", "...D(2021) 乙"), ("", "xB(2022)-> 丙"))
        a, b, c = root.findall(".//ol/li")
        self.assertEqual([(r.get("data-line"), r.get("data-part")) for r in a.findall("span")],
                         [("-", "first"), ("...", "second")])
        self.assertIsNone(b.find("span"))
        self.assertEqual(c.find("span").get("data-fade"), "down")

    def test_single(self):
        for plain in ("1974", "2011-06-", "2020-12-01 正文", "<strong>原文</strong>"):
            self.assertIsNone(render(("字段", plain)).find(".//ol"))
        self.assertIsNotNone(render(("字段", "E(2026-02-28)")).find(".//time"))
        self.assertIsNone(render(("字段", "N() 补充")).find(".//div[@class='gg-stamp']"))

    def test_fallback(self):
        for bad in ("D(2025-02-29)", "2025-13 错误", "R(2026-02-01 24:01)", "E()", "Q(2026) 错误"):
            with self.assertLogs(timeline.LOG, "WARNING"):
                root = render(("事件", "2020[^a] 正常"), ("", bad))
            self.assertIsNone(root.find(".//ol"))
            self.assertEqual(root.find(".//sup").tail, " 正常")

    def test_explicit_interval(self):
        root = render(("发行", "2018[^a] 甲"), ("", "=E(2020)[^b]"), ("", "...B(2023)-> 乙"))
        self.assertEqual([n.get("data-node") for n in root.findall(".//ol/li")], ["C", "E", "B"])
        self.assertEqual([n.get("href") for n in root.findall(".//sup/a")], ["#fn:a", "#fn:b"])
        self.assertEqual([n.get("data-line") for n in root.findall(".//li/span")], ["=", "...", "-"])

    def test_no_inferred_style(self):
        root = render(("主办（历任）", "2018 甲"), ("", "=E(2020)"), ("", "2025 乙"))
        self.assertEqual(root.find(".//tbody/tr/td").text, "主办（历任）")
        self.assertEqual([n.get("data-node") for n in root.findall(".//ol/li")], ["C", "E", "C"])
        self.assertEqual([n.get("data-line") for n in root.findall(".//li/span")], ["=", "-"])
        for old in ("2018~2020 甲", "~2018 甲", "2018~ 甲", "创刊时: 甲"):
            with self.assertLogs(timeline.LOG, "WARNING"):
                root = render(("发行", old), ("", "2023 乙"))
            self.assertIsNone(root.find(".//ol"))
            self.assertEqual(root.find(".//tbody/tr/td[2]").text, old)


if __name__ == "__main__":
    unittest.main()
