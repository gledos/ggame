"""给正文里的图片补上延迟加载和宽高（构建后运行）。

- 没写 loading 的 <img> 加 loading="lazy" decoding="async"，<iframe> 加 loading="lazy"：
  屏幕外的图片先不下载。浏览器自己决定提前多远开始下载；有 JS 时 media-polyfill.js
  会在图片离屏幕还有两屏时就让它开始下载，滚动时不用等。
- 没写高的 media.gledos.science 图片，按 media/image-sizes.csv 补上 width、height
  （scripts/update_image_sizes.py 生成）。主题的 CSS 是 max-width: 100%; height: auto，
  所以图片照样按栏宽缩放，只是浏览器能提前按比例留出位置，图片加载时页面不会跳动。
  作者只写了宽（如 {width="600"}）时，宽不动，按原图比例补上 height。
  写了高的、宽是百分比的（如 {width="50%"}）不动。
只改 <article> 正文里的标签。
"""

import csv
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
MEDIA = "https://media.gledos.science/"
TAG = re.compile(r"<(img|iframe)\b[^>]*>", re.I)


def attr(tag, name):
    m = re.search(rf'\s{name}\s*=\s*"([^"]*)"', tag, re.I)
    return m.group(1) if m else None


def main() -> None:
    sizes = {}
    file = ROOT / "media" / "image-sizes.csv"
    if file.is_file():
        with file.open(encoding="utf-8", newline="") as f:
            sizes = {row["key"]: (row["width"], row["height"]) for row in csv.DictReader(f)}

    pages = lazy = sized = 0

    def fix(match):
        nonlocal lazy, sized
        tag = match.group(0)
        name = match.group(1).lower()
        extra = ""
        if attr(tag, "loading") is None:
            extra += ' loading="lazy"' + (' decoding="async"' if name == "img" else "")
            lazy += 1
        src = attr(tag, "src") or ""
        width = attr(tag, "width")
        fixed = re.fullmatch(r"(\d+(?:\.\d+)?)(?:px)?", (width or "").strip())
        if name == "img" and src.startswith(MEDIA) and (width is None or fixed) and attr(tag, "height") is None:
            size = sizes.get(unquote(src[len(MEDIA):].split("#")[0].split("?")[0]))
            if size and fixed:
                extra += f' height="{max(1, round(float(fixed[1]) * int(size[1]) / int(size[0])))}"'
                sized += 1
            elif size:
                extra += f' width="{size[0]}" height="{size[1]}"'
                sized += 1
        if not extra:
            return tag
        end = -2 if tag.endswith("/>") else -1
        return tag[:end].rstrip() + extra + tag[end:]

    for page in SITE.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        start = html.find("<article")
        stop = html.find("</article>", start)
        if start < 0 or stop < 0:
            continue
        body = TAG.sub(fix, html[start:stop])
        if body != html[start:stop]:
            page.write_text(html[:start] + body + html[stop:], encoding="utf-8")
            pages += 1
    print(f"image_attrs：{pages} 页，{lazy} 个图片或内嵌框加了延迟加载，{sized} 张图片补了宽高")


if __name__ == "__main__":
    main()
