"""给构建好的页面补上读屏软件需要的标记（构建后运行，只改属性和隐藏文字，不改外观）。

主题模板编译在包里、或由 Markdown 扩展生成的部分，在这里统一处理：
- 没有名称的 <svg> 图标加 aria-hidden，读屏软件不再念「图像」；
- 标题后的 # 链接不进 Tab 顺序、也不念（目录里有同样的链接）；
- 正文里的脚注编号念作「脚注 3」，不是孤零零的「3」；
- 跳过导航的链接写明去向，进度条的名称改成中文。
"""
from pathlib import Path
import re

SITE = Path(__file__).resolve().parents[1] / "site"
SVG = re.compile(r"<svg\b(?![^>]*\s(?:aria-|role=))")
REF = re.compile(r'<a class="footnote-ref"([^>]*)>(\d+)</a>')


def main():
    pages = skips = 0
    for page in SITE.rglob("*.html"):
        old = html = page.read_text(encoding="utf-8")
        html = SVG.sub('<svg aria-hidden="true"', html)
        html = html.replace('<a class="headerlink"', '<a aria-hidden="true" tabindex="-1" class="headerlink"')
        html = REF.sub(r'<a class="footnote-ref" aria-label="脚注 \2"\1>\2</a>', html)
        html, n = re.subn(r'(<a href="#__skip" class="md-skip">)[^<]*', r"\g<1>跳到正文", html)
        html = html.replace('role="progressbar" aria-label="Loading"', 'role="progressbar" aria-label="载入进度"')
        skips += n
        if html != old:
            page.write_text(html, encoding="utf-8")
            pages += 1
    if not skips:
        raise SystemExit("a11y_markup：找不到「跳到正文」链接，主题的模板可能变了")
    print(f"a11y_markup：{pages} 页")


if __name__ == "__main__":
    main()
