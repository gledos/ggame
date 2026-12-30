"""给构建好的页面补上读屏软件需要的标记（构建后运行，只改属性和隐藏文字，不改外观）。

主题模板编译在包里、或由 Markdown 扩展生成的部分，在这里统一处理：
- 没有名称的 <svg> 图标加 aria-hidden，读屏软件不再念「图像」；
- 标题后的 # 链接不进 Tab 顺序、也不念（目录里有同样的链接）；
- 正文里的脚注编号念作「脚注 3」，不是孤零零的「3」；
- 跳过导航的链接写明去向，进度条的名称改成中文。
"""
import re

from .site import BuildError

SVG = re.compile(r"<svg\b(?![^>]*\s(?:aria-|role=))")
REF = re.compile(r'<a class="footnote-ref"([^>]*)>(\d+)</a>')
SKIP = re.compile(r'(<a href="#__skip" class="md-skip">)[^<]*')


def run(site):
    pages = skips = 0
    for page in site:
        html = SVG.sub('<svg aria-hidden="true"', page.html)
        html = html.replace('<a class="headerlink"', '<a aria-hidden="true" tabindex="-1" class="headerlink"')
        html = REF.sub(r'<a class="footnote-ref" aria-label="脚注 \2"\1>\2</a>', html)
        html, n = SKIP.subn(r"\g<1>跳到正文", html)
        html = html.replace('role="progressbar" aria-label="Loading"', 'role="progressbar" aria-label="载入进度"')
        skips += n
        pages += html != page.html
        page.html = html
    if not skips:
        raise BuildError("找不到「跳到正文」链接，主题的模板可能变了")
    return f"{pages} 页"
