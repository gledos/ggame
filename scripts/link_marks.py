"""给正文链接标好图标（构建后运行）：按 scripts/link_icons.py 的 SITES、FILES 判断，写成链接的 class。

样式 css/external_link_icon.css 只认这些 class，浏览器不用拿每个链接的网址去比对几百条规则。
class 写在 HTML 里，所以即时换页、脚注的悬浮预览（主题复制脚注的节点）、没有 JS 时都有图标。
脚本后加进正文的站外链接不会自动有图标，要在脚本里写上同样的 class（目前没有这种链接）。

须在所有往正文里加链接的步骤之后运行；放在搜索索引和订阅之后，不影响它们的内容。
"""

import re
from functools import cache
from html import unescape
from pathlib import Path

from link_icons import marks

SITE = Path(__file__).resolve().parent.parent / "site"
# 注释和脚本整段跳过
TAG = re.compile(r"<!--.*?-->|<(script|style)\b.*?</\1>|<a\b[^>]*>", re.S)
HREF = re.compile(r'\shref="([^"]*)"')
CLASS = re.compile(r'(\sclass=")([^"]*)')
# 样式本来就不给图标的（link_icons.py 的 SKIP），不用标
SKIP = {"glightbox", "headerlink", "footnote-backref"}
find = cache(marks)


def main() -> None:
    css = (SITE / "css" / "external_link_icon.css").read_text(encoding="utf-8")
    known = set(re.findall(r"\.(gg-[\w-]+)", css))
    pages = links = 0
    used = set()

    def fix(match: re.Match) -> str:
        nonlocal links
        tag = match[0]
        href = HREF.search(tag)
        if not tag.startswith("<a") or not href:
            return tag
        old = CLASS.search(tag)
        if old and SKIP & set(old[2].split()):
            return tag
        names = find(unescape(href[1]))
        if not names:
            return tag
        links += 1
        used.update(names)
        if old:
            return tag[:old.end()] + " " + " ".join(names) + tag[old.end():]
        return f'<a class="{" ".join(names)}"{tag[2:]}'

    for page in SITE.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        start, stop = html.find("<article"), html.rfind("</article>")
        if start < 0 or stop < 0:
            continue
        body = TAG.sub(fix, html[start:stop])
        if body != html[start:stop]:
            page.write_text(html[:start] + body + html[stop:], encoding="utf-8")
            pages += 1
    if not links:
        raise SystemExit("link_marks：没有找到要加图标的链接，检查 <article> 和链接的写法有没有变")
    if used - known:
        raise SystemExit(f"link_marks：样式里没有 {'、'.join(sorted(used - known))}。改过 SITES、FILES 以后要运行 uv run scripts/link_icons.py")
    print(f"link_marks：{pages} 页，{links} 个链接标好了图标")


if __name__ == "__main__":
    main()
