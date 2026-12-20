"""拆出侧栏目录数据，生成侧栏图标的样式。

1. 目录数据：由 overrides/partials/nav-data.html 在构建时写进主页的
   <script type="application/json" id="gg-nav-data">。这里取出来拆成 site/nav/<序号>.json，
   每个第一层条目一份，序号从 1 开始，同导航里的 __nav_<序号>；没有子节点的（如「主页」）不写。
   写完从主页里删掉这段数据，访客不用下载。js/nav-lazy.js 按需取用。
2. 图标样式：侧栏图标不再内嵌 SVG（见 overrides/partials/nav-item.html），
   这里把目录里用到的图标从 Zensical 自带的图标库读出来，写成 site/css/nav-icons.css 里的遮罩图。
   docs/css/nav-icons.css 只是占位，构建时被这里覆盖。

要在装了 Zensical 的环境里运行（读它的图标库），build-preview.sh 用 uv 运行。
"""

import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

import zensical_ui

from category_listing import sections

SITE = Path(__file__).resolve().parent.parent / "site"
ICONS = Path(zensical_ui.__file__).resolve().parent / "templates" / ".icons"
PATTERN = re.compile(r'\s*<script type="application/json" id="gg-nav-data">(.*?)</script>', re.S)

CSS_HEADER = """\
/* 侧栏图标（构建时由 scripts/nav_data.py 生成，不要手改）
 * 图标是 Zensical 自带的图标库里的 SVG，做成遮罩图，颜色跟着文字走。
 * 尺寸、透明度照搬主题的 .md-nav__link svg。 */
.gg-nav-icon {
  position: relative;
  flex-shrink: 0;
  width: 1.3em;
  height: 1.3em;
  opacity: 0.5;
  background-color: currentcolor;
  -webkit-mask: var(--gg-icon) center / contain no-repeat;
  mask: var(--gg-icon) center / contain no-repeat;
}

.md-nav__item .md-nav__link--active .gg-nav-icon {
  opacity: 1;
}
"""


def icon_names(node, names):
    if node.get("i"):
        names.add(node["i"])
    for child in node.get("c", ()):
        icon_names(child, names)


def icon_rule(name):
    svg = (ICONS / f"{name}.svg").read_text(encoding="utf-8").strip()
    if "xmlns=" not in svg:
        svg = svg.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    url = "data:image/svg+xml," + quote(svg, safe=" /:=;,'()-.")
    url = url.replace('"', "'")
    css_class = "gg-i-" + name.replace("/", "-")
    return f'.{css_class} {{ --gg-icon: url("{url}"); }}\n'


def main() -> None:
    index = SITE / "index.html"
    html = index.read_text(encoding="utf-8")
    match = PATTERN.search(html)
    if not match:
        raise SystemExit("nav_data：主页里没有找到 gg-nav-data，检查 overrides/main.html 和 partials/nav-data.html")
    tree = json.loads(match.group(1))

    out = SITE / "nav"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    written = 0
    for number, node in enumerate(tree, start=1):
        if not node.get("c"):
            continue
        data = json.dumps(node, ensure_ascii=False, separators=(",", ":"))
        (out / f"{number}.json").write_text(data, encoding="utf-8")
        written += 1
    index.write_text(html[: match.start()] + html[match.end():], encoding="utf-8")

    names = set()
    for node in tree:
        icon_names(node, names)
    css = CSS_HEADER + "\n" + "".join(icon_rule(name) for name in sorted(names))
    # 首页目录是分组的唯一来源。只给面包屑里的板块图标着色。
    for section in sections().values():
        if section["icon"] and section["group"] != "other":
            css += f'.md-path__link .{section["icon"]} {{ --gg-crumb: var(--gg-{section["group"]}-ink); }}\n'
    (SITE / "css" / "nav-icons.css").write_text(css, encoding="utf-8")

    print(f"nav_data：写入了 {written} 份目录数据（site/nav/），{len(names)} 个侧栏图标（site/css/nav-icons.css）")


if __name__ == "__main__":
    main()
