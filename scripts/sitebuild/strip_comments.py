"""发布的 CSS、JS 去掉注释和多余空白（构建后运行），访客少下载约四成。

只改 site/css/、site/js/ 里的副本；docs/css/、docs/js/ 里带注释的源文件不变，改样式和脚本照旧改那里。
每个文件开头留一行源文件的网址。第三方代码的来源和许可要跟着发布，写成 /*! … */，这里会保留。

变量名和语法都不改，浏览器开发者工具里仍能读懂。asset_versions 在它之后算版本号。
"""

import re

import rjsmin

from .site import DOCS, BuildError

AFTER = ("nav_data",)  # 它生成 css/nav-icons.css
SOURCE = "https://github.com/gledos/ggame/blob/master/docs/"

# 字符串和 url(…) 里的 /* 不是注释，先整段匹配掉
CSS = re.compile(r"""("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|url\(\s*[^"'\s)][^)]*\)|/\*!.*?\*/)|/\*.*?\*/""", re.S)


def strip_css(text: str) -> str:
    # 注释换成空格而不是直接删掉，免得把两边的选择器或数值连在一起
    text = CSS.sub(lambda m: m.group(1) or " ", text)
    return "\n".join(line for line in (line.strip() for line in text.splitlines()) if line) + "\n"


def strip_js(text: str) -> str:
    return rjsmin.jsmin(text, keep_bang_comments=True) + "\n"


def run(site):
    before = after = count = 0
    for suffix, strip in (("css", strip_css), ("js", strip_js)):
        for path in sorted((site.root / suffix).rglob(f"*.{suffix}")):
            name = path.relative_to(site.root).as_posix()
            old = path.read_text(encoding="utf-8")
            new = strip(old)
            if (DOCS / name).is_file():
                new = f"/* 带注释的源文件：{SOURCE}{name} */\n{new}"
            path.write_text(new, encoding="utf-8")
            before += len(old.encode())
            after += len(new.encode())
            count += 1
    if not count:
        raise BuildError("site/css/、site/js/ 里没有找到文件")
    return f"{count} 个 CSS、JS 文件，{before // 1024} KB → {after // 1024} KB（未压缩）"
