"""Render the wiki's category indexes from page front matter during a Zensical build."""
from collections import Counter
from html import escape
import json
import re
from urllib.parse import quote

from banner_assets import asset_url, banner_assets, resolve_banner
from wiki_content import DOCS, entry_pages, is_draft, read_meta, sections

from pymdownx.slugs import slugify
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor

MARKER = re.compile(r"^(>\s*)?\{\{ blog_content ([\w-]+) \}\}\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
SUB_ENTRIES = re.compile(r"^\{\{ sub_entries ([^{}]+?) \}\}\s*$")
RECENT = re.compile(r"^\{\{ recent_updates (\d+) \}\}\s*$")
SECTION_MAP = re.compile(r"^\{\{ section_map \}\}\s*$")
# 写在一行里任意位置的计数：{{ entry_count }} 条目数，{{ tag_count }} 标签数
COUNTS = re.compile(r"\{\{ (entry_count|tag_count) \}\}")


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
    banner = meta.get("banner")
    if not isinstance(banner, dict):
        return ""
    scene = banner.get("scene")
    art, *logos = banner_assets(scene)
    classes = ["gg-entry__banner"]
    if banner.get("position") == "right":
        classes.append("logo-right")
    if banner.get("shadow") is False:
        classes.append("no-shadow")
    width = banner.get("width")
    style = f' style="width:{width}%"' if type(width) in (int, float) and 0 < width <= 100 else ""
    mark = (f'<img class="gg-entry__logo off-glb" loading="lazy" alt="" src="{asset_url(logos[0], root)}"{style}>'
            if logos else "")
    cors = ' crossorigin="anonymous"' if scene == "birch" else ""  # 动画要读像素
    # 有浅色版的放两张图，样式按网站模式隐藏一张，隐藏的不会下载
    arts = ([(" only-dark", art), (" only-light", f"{scene}-light.webp")] if str(scene).endswith("-auto") else [("", art)])
    images = "".join(f'<img class="gg-entry__art{mode} off-glb" loading="lazy" alt="" src="{asset_url(name, root)}"{cors}>'
                     for mode, name in arts)
    return (f'<div class="{" ".join(classes)}" data-scene="{scene}" aria-hidden="true">{images}'
            f'{mark}</div>')


def site_root(folder):
    """从 docs/ 下某个文件夹的首页回到网站根目录的相对路径。"""
    return "../" * len(folder.relative_to(DOCS).parts)


def card_head(path, meta, folder):
    """三种卡片共用的上半部分：(横幅, 标题链接)。folder 是卡片所在页面的文件夹，网址相对于它。"""
    url = quote(path.relative_to(folder).with_suffix(".html").as_posix())
    title = escape(str(meta.get("title_full") or meta.get("title") or path.stem))
    banner = resolve_banner(path, meta.get("title"), meta.get("banner"))
    return entry_banner(dict(meta, banner=banner), site_root(folder)), f'<h3><a href="{url}"><span>{title}</span></a></h3>'


def render_card(path, meta, folder, section=None):
    """首页传入板块资料，板块清单则需要排序用的两个时间戳。"""
    root = site_root(folder)
    banner, heading = card_head(path, meta, folder)
    description = "" if banner else escape(str(meta.get("description") or ""))
    tags = "".join(
        f'<a class="gg-tag-chip gg-tag-chip--dense" href="{root}tags.html#{tag_slug(tag)}">'
        f'{escape(str(tag))}</a>' for tag in meta.get("tags") or []
    )
    label = ""
    if section is not None:
        date = escape(str(meta["date"]))
        attrs = f'data-group="{escape(section.get("group", "other"))}"'
        name = escape(section.get("title") or path.relative_to(folder).parts[0])
        label = f'{section_icon(section)}{name}'
    else:
        date = escape(timestamp(meta["date"]))
        created = escape(timestamp(meta.get("dateCreated") or meta["date"]))
        attrs = f'data-date="{date}" data-created="{created}"'
    day = date.replace("T", " ").partition(" ")[0]
    summary = f'<p>{description}</p>' if description else ""
    chips = f'<div class="post-tags">{tags}</div>' if tags else ""
    return (f'<div class="blog-post" {attrs}>{banner}'
            f'{heading}{summary}'
            f'<div class="gg-entry__footer"><small class="post-section">{label}'
            f'<time datetime="{date}">{day}</time></small>{chips}</div></div>')


def render_sub_entries(name):
    """父级条目（如 company/Apple/index.md）的子条目卡片，横幅下面是一句话。用法见 docs/mkdocs/新建页面.md。"""
    folder = DOCS / name
    index = folder / "index.md"
    if not index.is_file():
        raise ValueError(f"{{{{ sub_entries {name} }}}}：找不到 docs/{name}/index.md")
    cards = []
    for path, meta in listed_entries(name):
        if path != index:
            banner, heading = card_head(path, meta, folder)
            text = escape(str(meta.get("teaser") or meta.get("description") or ""))
            cards.append(f'<div class="blog-post">{banner}{heading}<p>{text}</p></div>')
    if not cards:
        raise ValueError(f"{{{{ sub_entries {name} }}}}：这个文件夹里没有条目")
    return f'<div class="category-listing gg-sub-entries">{"".join(cards)}</div>'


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
    info = sections()
    cards = [render_card(path, meta, DOCS, info.get(path.relative_to(DOCS).parts[0], {}))
             for _, path, meta in entries[:limit]]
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
    cards = [render_card(path, meta, folder) for path, meta in entries]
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
        fence = ""  # 代码块里的标记是示例，原样显示
        for index, line in enumerate(lines):
            edge = FENCE.match(line)
            if fence:
                if edge and edge[1].startswith(fence) and not edge[2].strip():
                    fence = ""
                continue
            if edge and not (edge[1][0] == "`" and "`" in edge[2]):
                fence = edge[1]
                continue
            if "{{ " in line and COUNTS.search(line):
                line = lines[index] = COUNTS.sub(lambda found: count(found[1]), line)
            if line.strip() == "{{ entry_catalog }}":
                lines[index] = self.md.htmlStash.store(render_catalog())
                continue
            if SECTION_MAP.fullmatch(line):
                lines[index] = self.md.htmlStash.store(render_section_map())
                continue
            children = SUB_ENTRIES.fullmatch(line)
            if children:
                lines[index] = self.md.htmlStash.store(render_sub_entries(children[1]))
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
