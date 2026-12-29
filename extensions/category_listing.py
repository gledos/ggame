"""Render the wiki's category indexes from page front matter during a Zensical build."""
from collections import Counter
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


def entry_banner(meta, root=""):
    banner = meta.get("search_banner")
    if not isinstance(banner, dict):
        return ""
    scene = str(banner.get("scene", ""))
    if not re.fullmatch(r"[a-z0-9-]+", scene):
        return ""
    assets = root + "assets/search/"
    art, logo = f"{scene}.webp", f"{scene}-logo.webp"
    if scene == "birch":
        art, logo = "birch.jpg", "minecraft-logo.png"
    classes = ["gg-entry__banner"]
    if banner.get("position") == "right":
        classes.append("logo-right")
    if banner.get("shadow") is False:
        classes.append("no-shadow")
    width = banner.get("width")
    style = f' style="width:{width}%"' if type(width) in (int, float) and 0 < width <= 100 else ""
    return (f'<div class="{" ".join(classes)}" data-scene="{scene}" aria-hidden="true">'
            f'<img class="gg-entry__art off-glb" loading="lazy" alt="" src="{assets}{art}">'
            f'<img class="gg-entry__logo off-glb" loading="lazy" alt="" src="{assets}{logo}"{style}></div>')


def entry_content(meta, title, root=""):
    banner = entry_banner(meta, root)
    if banner:
        return banner, f'<span>{title}</span>', ""
    return "", title, f'<p>{escape(str(meta.get("description") or ""))}</p>'


def entry_tags(meta, root):
    return "".join(
        f'<a class="gg-tag-chip gg-tag-chip--dense" href="{root}tags.html#{tag_slug(tag)}">'
        f'{escape(str(tag))}</a>' for tag in meta.get("tags") or []
    )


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
        banner, title, desc = entry_content(meta, title)
        icon = "" if banner else section_icon(section_info)
        tags = f'<div class="post-tags">{entry_tags(meta, "")}</div>' if banner else ""
        day = escape(date.partition("T")[0])
        group = escape(section_info.get("group", "other"))
        cards.append(f'<div class="blog-post" data-group="{group}">{banner}{icon}'
                     f'<div class="gg-entry__body"><small class="post-section">{section}'
                     f'<time datetime="{escape(date)}">{day}</time></small>'
                     f'<h3><a href="{url}">{title}</a></h3>{desc}{tags}</div></div>')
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


def tag_slug(tag):
    return quote(slugify(case="lower")(str(tag), "-"))


def listed_entries(category):
    """板块清单里的条目：(路径, front matter)，按更新时间从新到旧。"""
    entries = []
    for path in sorted((DOCS / category).rglob("*.md")):
        if is_draft(path):
            continue
        meta = read_meta(path)
        if meta is None or meta.get("exclude_from_blog") or not meta.get("date"):
            continue
        entries.append((path, meta))
    entries.sort(key=lambda entry: timestamp(entry[1]["date"]), reverse=True)
    return entries


def timestamp(value):
    return str(value).replace("T", " ")


LISTING_SHOWN = 20   # 清单一开始显示几篇，其余点「显示更多」（css/category-listing.css 的 nth-child 要一起改）
ARROW = ('<svg class="gg-sort-arrow" aria-hidden="true" viewBox="0 0 24 24">'
         '<path d="M11 4h2v12.2l5.6-5.6L20 12l-8 8-8-8 1.4-1.4 5.6 5.6z"/></svg>')
FILTER_ICON = ('<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5.5 7A1.5 1.5 0 0 1 4 5.5 1.5 1.5 0 0 1 5.5 4 '
               '1.5 1.5 0 0 1 7 5.5 1.5 1.5 0 0 1 5.5 7m15.9 4.6-9-9C12.05 2.24 11.55 2 11 2H4c-1.11 0-2 .89-2 2v7c0 .55.22 1.05.59 1.41l9 9'
               'c.36.36.86.59 1.41.59s1.05-.23 1.41-.59l7-7c.37-.36.59-.86.59-1.41 0-.56-.23-1.06-.59-1.42"/></svg>')
SEARCH_ICON = '<svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'


def render_filter(entries):
    """标签筛选（与标签页共用 js/tag-facets.js 和 .gg-filter-chip）。
    至少两个标签各用在两篇以上时才有意义，否则不输出。"""
    counts = Counter(str(tag) for _, meta in entries for tag in dict.fromkeys(meta.get("tags") or []))
    if sum(1 for number in counts.values() if number > 1) < 2:
        return "", ""
    chips = "".join(
        f'<li><button type="button" class="gg-tag-chip gg-filter-chip" aria-pressed="false" data-tag="{tag_slug(tag)}">{escape(tag)}'
        f'<span class="gg-filter-chip__count" style="min-width: {len(str(number))}ch">{number}</span></button></li>'
        for tag, number in sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold())))
    button = (f'<button type="button" class="gg-listing__filter-btn" aria-expanded="false" data-gg-listing-filter>'
              f'{FILTER_ICON}标签<span class="gg-listing__chosen" hidden></span></button>')
    panel = (f'<div class="gg-expand gg-listing__filter"><div><ul class="gg-tags__chips">{chips}</ul>'
             '<button type="button" class="gg-text-btn" data-gg-tag-clear hidden>清除筛选</button></div></div>')
    return button, panel


def render_listing(category):
    """板块首页的条目清单。全部条目都在 HTML 里；第 20 篇之后先由 CSS 藏起来，
    排序、筛选、显示更多在 js/category-listing.js。"""
    folder = DOCS / category
    entries = listed_entries(category)
    cards = []
    for path, meta in entries:
        date = timestamp(meta["date"])
        created = timestamp(meta.get("dateCreated") or meta["date"])
        title = escape(str(meta.get("title_full") or meta.get("title") or path.stem))
        url = quote(path.relative_to(folder).with_suffix(".html").as_posix())
        tags = entry_tags(meta, "../")
        banner, title, desc = entry_content(meta, title, "../")
        cards.append(f'<div class="blog-post" data-date="{escape(date)}" data-created="{escape(created)}">'
                     f'{banner}<div class="gg-entry__body">'
                     f'<small class="post-section"><time datetime="{escape(date)}">{escape(date.partition(" ")[0])}</time></small>'
                     f'<h3><a href="{url}">{title}</a></h3>{desc}'
                     f'<div class="post-tags">{tags}</div></div></div>')
    button, panel = render_filter(entries)
    tools = ('<div class="gg-listing__tools"><div class="gg-button-group gg-button-group--s" role="group" aria-label="排序">'
             f'<button type="button" aria-pressed="true" data-gg-order="date">最近更新{ARROW}</button>'
             f'<button type="button" aria-pressed="false" data-gg-order="created">创建时间{ARROW}</button></div>'
             f'{button}<span class="gg-listing__count">{len(cards)} 篇</span></div>{panel}')
    more = ""
    if len(cards) > LISTING_SHOWN:
        more = (f'<button type="button" class="gg-btn gg-btn--tonal gg-listing__more" data-gg-listing-more>'
                f'显示更多（还有 {len(cards) - LISTING_SHOWN} 篇）</button>')
    return (f'<div class="category-listing gg-listing" data-gg-initial>{tools}'
            f'<div class="gg-listing__list" data-blog-page="1">{"".join(cards)}</div>{more}</div>')


HEADING = re.compile(r"^## +(.+?)(?:\s*\{:?[^}]*\})?\s*$")


def render_section_top(category, lines):
    """板块首页的两块：只搜本板块的搜索栏；清单后面还有别的小节时，跳过去的按钮（没有就是空的）。"""
    info = sections().get(category, {})
    name = escape(info.get("title") or category)
    jumps = []
    after = comment = False
    for line in lines:
        if "<!--" in line:
            comment = True
        if not comment:
            if MARKER.fullmatch(line):
                after = True
            elif after and (heading := HEADING.match(line)):
                text = heading[1].strip()
                jumps.append(f'<a class="gg-icon-btn gg-icon-btn--label gg-jump" href="#{slugify(case="lower")(text, "-")}">'
                             f'{escape(text)}{ARROW}</a>')
        if "-->" in line:
            comment = False
    top = (f'<div class="gg-section-top" data-group="{escape(info.get("group", "other"))}">'
           f'<a href="../catalog.html#catalog-{escape(category)}" class="gg-searchbar" data-gg-search-open '
           f'data-gg-search-section="{escape(category)}" data-gg-search-name="{name}">{SEARCH_ICON}'
           f'<span>搜索{name}板块的 {len(listed_entries(category))} 个条目</span></a></div>')
    nav = f'<nav class="gg-section-jumps" aria-label="跳到清单后面的内容">{"".join(jumps)}</nav>' if jumps else ""
    return top, nav


def lay_out_section(category, lines, store):
    """板块首页的排版：介绍（第一个 ## 之前的段落）→ 搜索栏 → 清单标题，右边是跳转按钮 → 清单。"""
    top, nav = render_section_top(category, lines)
    headings = [index for index, line in enumerate(lines) if line.startswith("## ")]
    marker = next(index for index, line in enumerate(lines) if MARKER.fullmatch(line))
    lines = list(lines)
    if nav:
        title = max(index for index in headings if index < marker)
        lines[title:title + 1] = ['<div class="gg-section-head" markdown="1">', "", lines[title], "", store(nav), "", "</div>"]
    first = headings[0] if headings else marker
    return [*lines[:first], store(top), "", *lines[first:]]


class CategoryListings(Preprocessor):
    def run(self, lines):
        # 板块首页（docs/<板块>/index.md，含有本板块的条目清单）的第一屏
        own = next((found[2] for line in lines if (found := MARKER.fullmatch(line)) and not found[1]), None)
        if own:
            lines = lay_out_section(own, lines, self.md.htmlStash.store)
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
