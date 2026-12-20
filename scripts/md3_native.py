"""Build the「Zensical 原生样式」copy of the MD3 page, for its side-by-side comparisons.

docs/mkdocs/MD3.md shows each component twice: as this site draws it, and in an <iframe> that loads
site/mkdocs/MD3-native.html?demo=<示例的 id>. That file is a copy of the built MD3 page with every
stylesheet of this site (css/*.css from extra_css) removed, so only Zensical's own styles apply.
The copy also gets a small <style> and <script>: only the element named by ?demo= shows (not #id: a same-origin iframe jumping to an anchor scrolls the parent page too),
the frame cannot scroll (wheel and trackpad scrolling go to the MD3 page) and fits its height to the example;
it loses its own iframes (no nesting), the Pagefind marker (not searchable) and gets noindex.

Run after mark_pagefind_body.py and image_attrs.py (see build-preview.sh).
"""
import re
from pathlib import Path

SITE = Path("site")
SOURCE = SITE / "mkdocs" / "MD3.html"
TARGET = SITE / "mkdocs" / "MD3-native.html"

# 只显示地址 ?demo=<id> 指向的那个示例：它本身、它的祖先和后代留下，其余隐藏。
# 不用 #<id>：同源 iframe 跳到锚点时，浏览器会连外面的 MD3 页一起滚过去（每个对比窗口载入时都滚一次）。
ONLY_TARGET = """<meta name="robots" content="noindex">
<style>
  html:not(.gg-demo-ready) body { visibility: hidden; }
  body :not(.gg-demo, .gg-demo *, :has(.gg-demo), head, head *) { display: none !important; }
  :has(.gg-demo) { margin: 0 !important; padding: 0 !important; max-width: none !important; min-height: 0 !important; }
  .gg-demo { margin: .6rem !important; }
  /* 窗口本身不能滚动：触控板、滚轮的滑动交给外面的 MD3 页 */
  html, body { overflow: hidden !important; }
</style>
<script>
  addEventListener("DOMContentLoaded", () => {
    const id = new URLSearchParams(location.search).get("demo");
    const demo = id && document.getElementById(id);
    if (demo) demo.classList.add("gg-demo");
    document.documentElement.classList.add("gg-demo-ready");
  });
  // 条目里写好的高度按桌面宽度量过；窗口窄、文字换行变高时，把外面的 iframe 调到正好装下示例
  addEventListener("load", () => {
    const frame = window.frameElement, demo = document.querySelector(".gg-demo");
    if (!frame || !demo) return;
    const fit = () => {
      scrollTo(0, 0);
      const h = Math.ceil(demo.getBoundingClientRect().bottom + parseFloat(getComputedStyle(demo).marginBottom));
      if (Math.abs(frame.getBoundingClientRect().height - h) > 1) frame.style.height = h + "px";
    };
    fit();
    new ResizeObserver(fit).observe(demo);
    addEventListener("scroll", () => scrollTo(0, 0));
  });
</script>
"""


def main():
    html = SOURCE.read_text(encoding="utf-8")
    links = re.findall(r'<link rel="stylesheet" href="[^"]*?\bcss/[^"]+\.css[^"]*">', html)
    if not links:
        raise SystemExit("scripts/md3_native.py：MD3.html 里没找到本站的 css/*.css，模板可能变了")
    for link in links:
        html = html.replace(link, "")
    html, frames = re.subn(r'<iframe class="gg-compare__native"[^>]*></iframe>', "", html)
    if not frames:
        raise SystemExit("scripts/md3_native.py：MD3.html 里没有对比用的 <iframe class=\"gg-compare__native\">")
    html = html.replace(" data-pagefind-body", "")
    # 脚注区没有 id，补一个，好让 iframe 指向它
    html = html.replace('<div class="footnote">', '<div class="footnote" id="demo-footnotes">', 1)
    html = html.replace("</head>", ONLY_TARGET + "</head>", 1)
    TARGET.write_text(html, encoding="utf-8")
    print(f"MD3 对比页：去掉 {len(links)} 个本站样式表，{frames} 个对比窗口 → {TARGET}")


if __name__ == "__main__":
    main()
