"""避免即时导航初始化时重写已加载的样式表 href，导致 Chrome 短暂移除整站样式。

只替换 head 里本站的 CSS，原位置、顺序、独立文件缓存都保留。本站部署在域名根目录，
所以各层级页面都能用同一份根路径，换页时主题也能认出相同的 style 元素并复用。
须在 md3_native.py 移除对比页的自定义样式之后运行。
"""
import re
from pathlib import Path

LINK = re.compile(r'<link rel="stylesheet" href="(?:\.\.?/|/)*((?:assets/stylesheets|css)/[\w./-]+\.css)">')


def main():
    pages = 0
    for page in Path("site").rglob("*.html"):
        head, end, body = page.read_text(encoding="utf-8").partition("</head>")
        if not end:
            continue
        head, count = LINK.subn(r'<style>@import url("/\1");</style>', head)
        if count:
            page.write_text(head + end + body, encoding="utf-8")
            pages += 1
    if not pages:
        raise SystemExit("没有找到站内样式表，请检查主题的 link 格式")
    print(f"已为 {pages} 页保留即时导航期间的样式")


if __name__ == "__main__":
    main()
