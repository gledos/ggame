"""Keep the agent entry point short while retaining Zensical's full page list."""
from pathlib import Path

site = Path(__file__).resolve().parents[1] / "site"
index = site / "llms.txt"
intro, section, _ = index.read_text(encoding="utf-8").partition("\n## 全站条目\n")
if not section:
    raise ValueError("Missing 全站条目 section in Zensical's llms.txt")

index.replace(site / "llms-pages.txt")
index.write_text(intro.rstrip() + """

引用条目时可沿文末脚注核对来源。条目对应的网页与 Markdown 文件位于同一目录，扩展名为 `.html`。

## 浏览入口

- [首页与板块分类](index.md)
- [游戏](game/index.md)
- [规则](rule/index.md)
- [新闻存档](news_archive/index.md)
- [全部条目的 Markdown 链接](llms-pages.txt)
""", encoding="utf-8")
