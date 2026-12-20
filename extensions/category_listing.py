"""Render the wiki's category indexes from page front matter during a Zensical build."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote

import yaml
from pymdownx.slugs import slugify
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor

DOCS = Path(__file__).resolve().parents[1] / "docs"
MARKER = re.compile(r"^(>\s*)?\{\{ blog_content ([\w-]+) \}\}\s*$")
RECENT = re.compile(r"^\{\{ recent_updates (\d+) \}\}\s*$")
SECTION_MAP = re.compile(r"^\{\{ section_map \}\}\s*$")
# 写在一行里任意位置的计数：{{ entry_count }} 条目数，{{ tag_count }} 标签数
COUNTS = re.compile(r"\{\{ (entry_count|tag_count) \}\}")
# 首页的四个分组（docs/index.md 里的 wiki-group-xxx），决定各板块的配色
GROUP = re.compile(r'class="wiki-directory wiki-group-([\w-]+)"')
GROUP_LINK = re.compile(r"\]\(([\w-]+)/index\.md\)")


def read_meta(path):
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
    """各板块的标题、图标（侧栏图标的 CSS 类，见 scripts/nav_data.py）和首页上的分组。"""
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


def count(kind):
    if kind == "entry_count":
        return str(sum(1 for _ in entry_pages()))
    tags = set()
    for path in DOCS.rglob("*.md"):
        if not is_draft(path):
            tags.update(str(tag) for tag in (read_meta(path) or {}).get("tags") or [])
    return str(len(tags))


def section_icon(info):
    """板块图标：与侧栏用同一个图标，底板形状和颜色跟着分组（css/md3.css）。"""
    if not info.get("icon"):
        return ""
    return (f'<span class="gg-entry__icon" aria-hidden="true">'
            f'<span class="gg-nav-icon {escape(info["icon"])}"></span></span>')


def render_section_map():
    """标签页用的板块资料（js/tags.js 读取）：文件夹 → 标题、图标、分组。"""
    data = json.dumps(sections(), ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/json" id="gg-sections">{data}</script>'


def render_recent(limit):
    """Newest dated entries across all category folders, for the home page."""
    entries = []
    for path in entry_pages():
        if path.name == "index.md":
            continue
        meta = read_meta(path)
        if not meta or meta.get("exclude_from_blog") or not meta.get("date"):
            continue
        entries.append((str(meta["date"]), path, meta))
    entries.sort(key=lambda entry: entry[0], reverse=True)
    cards = []
    info = sections()
    for date, path, meta in entries[:limit]:
        relative = path.relative_to(DOCS)
        section_info = info.get(relative.parts[0], {})
        section = escape(section_info.get("title") or relative.parts[0])
        title = escape(str(meta.get("title_full") or meta.get("title") or path.stem))
        url = quote(relative.with_suffix(".html").as_posix())
        desc = escape(str(meta.get("description") or ""))
        day = escape(date.partition("T")[0])
        group = escape(section_info.get("group", "other"))
        cards.append(f'<div class="blog-post" data-group="{group}">{section_icon(section_info)}'
                     f'<div class="gg-entry__body"><small class="post-section">{section}'
                     f'<time datetime="{escape(date)}">{day}</time></small>'
                     f'<h3><a href="{url}">{title}</a></h3><p>{desc}</p></div></div>')
    return ('<div class="category-listing recent-updates"><div data-blog-page="1">'
            + "".join(cards) + '</div></div>')


def render_catalog():
    """单页标题索引。普通链接在不执行脚本的存档中也能浏览。"""
    groups = {}
    for path in sorted(entry_pages()):
        rel = path.relative_to(DOCS)
        meta = read_meta(path) or {}
        title = str(meta.get("title_full") or meta.get("title") or path.stem)
        url = quote(rel.with_suffix(".html").as_posix())
        groups.setdefault(rel.parts[0], []).append((title, url))
    info = sections()
    jumps, blocks = [], []
    for folder, items in groups.items():
        name = escape(info.get(folder, {}).get("title") or folder)
        anchor = "catalog-" + escape(folder)
        jumps.append(f'<a class="gg-tag-chip" href="#{anchor}">{name}（{len(items)}）</a>')
        links = "".join(f'<li><a href="{url}">{escape(title)}</a></li>'
                        for title, url in sorted(items, key=lambda item: item[0].casefold()))
        blocks.append(f'<section><h2 id="{anchor}">{name}</h2><ul>{links}</ul></section>')
    return ('<div class="gg-catalog">'
            '<div class="gg-catalog-tools" hidden><label class="gg-searchbar">'
            '<input type="search" aria-label="筛选条目标题" placeholder="输入标题关键词" autocomplete="off">'
            '</label><span role="status"></span></div>'
            '<nav aria-label="跳到板块">' + "".join(jumps) + '</nav>' + "".join(blocks) + '</div>')


def render_listing(category):
    folder = DOCS / category
    entries = []
    for path in sorted(folder.rglob("*.md")):
        if is_draft(path):
            continue
        meta = read_meta(path)
        if meta is None:
            continue
        if meta.get("exclude_from_blog") or not meta.get("date"):
            continue
        date = str(meta["date"]).replace("T", " ")
        title = escape(str(meta.get("title_full") or meta.get("title") or path.stem))
        url = quote(path.relative_to(folder).with_suffix(".html").as_posix())
        tags = "".join(
            f'<a class="gg-tag-chip gg-tag-chip--dense" href="../tags.html#{quote(slugify(case="lower")(str(tag), "-"))}">'
            f'{escape(str(tag))}</a>' for tag in meta.get("tags") or []
        )
        desc = escape(str(meta.get("description") or ""))
        entries.append((date, f'<div class="blog-post"><div class="gg-entry__body">'
                              f'<small class="post-section"><time datetime="{escape(date)}">{escape(date.partition(" ")[0])}</time></small>'
                              f'<h3><a href="{url}">{title}</a></h3><p>{desc}</p>'
                              f'<div class="post-tags">{tags}</div></div></div>'))
    entries.sort(key=lambda entry: entry[0], reverse=True)
    groups = []
    links = []
    for start in range(0, len(entries), 50):
        number = start // 50 + 1
        cards = "".join(card for _, card in entries[start:start + 50])
        # 第一页之外先藏起来、第一页的页码标成当前页：分页脚本只在点页码时才改，打开页面时不跳动
        hidden = " hidden" if number > 1 else ""
        current = ' aria-current="page"' if number == 1 else ""
        groups.append(f'<div data-blog-page="{number}"{hidden}>{cards}</div>')
        links.append(f'<a href="#blog-p{number}"{current}>{number}</a>')
    nav = ''
    if len(links) > 1:
        # 没有脚本时分页不起作用：把所有页都显示出来，页码藏起来（只在禁用脚本时生效，不会闪）
        nav = ('<nav aria-label="条目分页">' + " ".join(links) + '</nav>'
               '<noscript><style>.category-listing [data-blog-page][hidden]{display:grid;margin-top:.4rem}'
               '.category-listing nav{display:none}</style></noscript>')
    return '<div class="category-listing">' + "".join(groups) + nav + '</div>'


class CategoryListings(Preprocessor):
    def run(self, lines):
        for index, line in enumerate(lines):
            if "{{ " in line and COUNTS.search(line):
                line = lines[index] = COUNTS.sub(lambda found: count(found[1]), line)
            if line.strip() == "{{ entry_catalog }}":
                lines[index] = self.md.htmlStash.store(render_catalog())
                continue
            if SECTION_MAP.fullmatch(line):
                lines[index] = self.md.htmlStash.store(render_section_map())
                continue
            recent = RECENT.fullmatch(line)
            if recent:
                lines[index] = self.md.htmlStash.store(render_recent(int(recent[1])))
                continue
            match = MARKER.fullmatch(line)
            if match:
                html = render_listing(match[2])
                lines[index] = (match[1] or "") + self.md.htmlStash.store(html)
        return lines


class ListingExtension(Extension):
    def extendMarkdown(self, md):
        md.preprocessors.register(CategoryListings(md), "wiki_categories", 29)


def makeExtension(**kwargs):
    return ListingExtension(**kwargs)
