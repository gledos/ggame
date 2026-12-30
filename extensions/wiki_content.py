"""docs/ 里有哪些内容：front matter、草稿、条目和板块。

Markdown 扩展和构建步骤都从这里取，不各自解析。这里只依赖源文件，不涉及 HTML。
"""
from functools import lru_cache
from pathlib import Path
import re

import yaml

DOCS = Path(__file__).resolve().parents[1] / "docs"
# 首页的四个分组（docs/index.md 里的 wiki-group-xxx），决定各板块的配色
GROUP = re.compile(r'class="wiki-directory wiki-group-([\w-]+)"')
GROUP_LINK = re.compile(r"\]\(([\w-]+)/index\.md\)")


def read_meta(path):
    """front matter。没有时返回 None，空的返回 {}。结果有缓存，调用方不要改它。"""
    return _read_meta(path, path.stat().st_mtime_ns)


@lru_cache(maxsize=None)
def _read_meta(path, _modified):
    with path.open(encoding="utf-8") as source:
        if source.readline().strip() != "---":
            return None
        header = []
        for line in source:
            if line.strip() == "---":
                break
            header.append(line)
    return yaml.safe_load("".join(header)) or {}


def is_draft(path):
    """与 mkdocs.yml 的 draft_docs 保持一致，草稿不进任何列表。"""
    return path.name.startswith("_") or path.is_relative_to(DOCS / "mkdocs" / "测试")


def sections():
    """各板块的标题、图标（侧栏图标的 CSS 类，见 scripts/sitebuild/nav_data.py）和首页上的分组。"""
    groups = {}
    group = None
    for line in (DOCS / "index.md").read_text(encoding="utf-8").splitlines():
        found = GROUP.search(line)
        if found:
            group = found[1]
        for folder in GROUP_LINK.findall(line):
            if group:
                groups[folder] = group
    result = {}
    for index in sorted(DOCS.glob("*/index.md")):
        meta = read_meta(index) or {}
        folder = index.parent.name
        icon = str(meta.get("icon") or "")
        result[folder] = {
            "title": str(meta.get("title") or folder),
            "icon": "gg-i-" + icon.replace("/", "-") if icon else "",
            "group": groups.get(folder, "other"),
        }
    return result


def entry_pages():
    """各板块里的条目（不含板块首页、草稿和建站笔记 mkdocs/）。
    子文件夹的 index.md（如 company/Apple/index.md）是条目，照算。与 js/random.js 的挑选范围一致。"""
    for path in DOCS.glob("*/**/*.md"):
        parts = path.relative_to(DOCS).parts
        if len(parts) == 2 and path.name == "index.md" or is_draft(path) or parts[0] == "mkdocs":
            continue
        yield path
