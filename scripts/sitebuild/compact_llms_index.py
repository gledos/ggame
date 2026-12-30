"""Keep the agent entry point short while retaining Zensical's full page list."""
from pathlib import Path
from urllib.parse import unquote
import re

from .site import BuildError

ENTRY = """

引用条目时可沿文末脚注核对来源。条目对应的网页与 Markdown 文件位于同一目录，扩展名为 `.html`。

## 浏览入口

- [首页与板块分类](index.md)
- [游戏](game/index.md)
- [规则](rule/index.md)
- [新闻存档](news_archive/index.md)
- [全部条目的 Markdown 链接](llms-pages.txt)
"""


def run(site):
    index = site.root / "llms.txt"
    intro, section, _ = index.read_text(encoding="utf-8").partition("\n## 全站条目\n")
    if not section:
        raise BuildError("Zensical 生成的 llms.txt 里没有「全站条目」一节，检查 mkdocs.yml 的 llmstxt 设置")
    lines = index.read_text(encoding="utf-8").splitlines(keepends=True)
    for page in site:
        if not page.no_crawl:
            continue
        md = Path(page.path).with_suffix(".md")
        url = site.url + md.as_posix()
        filtered = [line for line in lines if f"<{url}>" not in unquote(line)]
        if len(filtered) != len(lines) - 1:
            raise BuildError(f"无法从 llms.txt 唯一定位 {md}")
        lines = filtered
        (site.root / md).unlink()
        page.html = re.sub(r'<link rel="alternate" type="text/markdown" [^>]+>', "", page.html)
    (site.root / "llms-pages.txt").write_text("".join(lines), encoding="utf-8")
    index.write_text(intro.rstrip() + ENTRY, encoding="utf-8")
    return "完整清单移到 llms-pages.txt"
