"""Rewrite the built tags page (site/tags.html) into chips + grouped lists.

Zensical's tags plugin renders every tag as a heading <hN id=…><span class="md-tag">…</span></h3>
followed by a <ul> of links. This script runs after the build and replaces that run of
blocks with the page's final markup, so nothing moves when the page loads:

- a filter bar: a text field, a sort switch and one chip per tag (most used first);
- one list per tag, keeping Zensical's heading id so links like tags.html#steam still land,
  each entry with its section's icon and name (from the {{ section_map }} JSON that
  extensions/category_listing.py puts on the page; removed here);
- entries past the fifth go into a native <details>, so expanding needs no script.

js/tags.js only reacts to clicks and typing (sorting, filtering). Styles: css/tags.css.
If Zensical changes its tags markup, this script stops the build instead of guessing.
"""
from html import escape, unescape
import json
from pathlib import Path
import re

PAGE = Path(__file__).resolve().parents[1] / "site" / "tags.html"
SHOWN = 5   # entries shown before 「展开其余 N 篇」

SECTION_MAP = re.compile(r'<script type="application/json" id="gg-sections">(.*?)</script>', re.S)
TAG = re.compile(
    r'\s*<h(?P<level>[2-6]) id="(?P<id>[^"]+)"><span class="md-tag">(?P<name>[^<]+)</span></h(?P=level)>\s*'
    r'<ul>(?P<items>.*?)</ul>', re.S)
ITEM = re.compile(r'<li>\s*<a href="(?P<href>[^"]+)">\s*(?P<title>.*?)\s*</a>\s*</li>', re.S)


def fail(message):
    raise SystemExit(f"tags_page: {message}（Zensical 的标签列表结构可能变了，请检查 site/tags.html）")


def entry(href, title, sections):
    folder = unescape(href).removeprefix("./").split("/", 1)[0]
    info = sections.get(folder, {})
    icon = (f'<span class="gg-entry__icon" aria-hidden="true">'
            f'<span class="gg-nav-icon {escape(info["icon"])}"></span></span>') if info.get("icon") else ""
    return (f'<li><a href="{href}" data-group="{escape(info.get("group", "other"))}">{icon}'
            f'<span class="gg-tag__title">{title}</span>'
            f'<span class="gg-tag__section">{escape(info.get("title", folder))}</span></a></li>')


def main():
    html = PAGE.read_text(encoding="utf-8")
    found = SECTION_MAP.search(html)
    if not found:
        fail("找不到 gg-sections（docs/tags.md 里的 {{ section_map }}）")
    sections = json.loads(found[1].replace("<\\/", "</"))
    html = html.replace(found[0], "")

    blocks = list(TAG.finditer(html))
    if not blocks:
        fail("找不到标签列表")
    # 标签列表应当连成一片：只替换第一个到最后一个之间
    start, end = blocks[0].start(), blocks[-1].end()
    if TAG.sub("", html[start:end]).strip():
        fail("标签列表之间夹着别的内容")

    tags = []
    for block in blocks:
        items = ITEM.findall(block["items"])
        if not items:
            fail(f"标签 {block['name']} 下没有条目")
        tags.append((block["id"], block["name"], items))
    tags.sort(key=lambda tag: -len(tag[2]))   # sort() 是稳定的：同样多时保留原来的字母顺序

    chips = "".join(
        f'<li><a class="gg-tag-chip gg-filter-chip" href="#{tag_id}" data-tag="{tag_id}">{name}'
        # 数字的宽度按原来的位数留好：筛选时数字会变小（11 → 1），标签不能因此变短、挤动后面的标签
        f'<span class="gg-filter-chip__count" style="min-width: {len(str(len(items)))}ch">{len(items)}</span></a></li>'
        for tag_id, name, items in tags)
    lists = []
    for tag_id, name, items in tags:
        rows = [entry(href, title, sections) for href, title in items]
        more = ""
        if len(rows) > SHOWN:
            more = (f'<details class="gg-tag__more"><summary class="gg-text-btn">展开其余 {len(rows) - SHOWN} 篇</summary>'
                    f'<ul>{"".join(rows[SHOWN:])}</ul></details>')
        lists.append(
            f'<section class="gg-tag" data-tag="{tag_id}" data-name="{name}" data-count="{len(items)}"'
            # css/tags.css 的瀑布流按条目数算高度
            f' style="--rows: {min(len(rows), SHOWN)}; --more: {max(len(rows) - SHOWN, 0)}">'
            f'<h2 id="{tag_id}"><span class="gg-tag__hash" aria-hidden="true">#</span>{name}'
            f'<span class="gg-tag__count">{len(items)} 篇</span></h2>'
            f'<ul>{"".join(rows[:SHOWN])}</ul>{more}</section>')

    page = (
        '<div class="gg-tags">'
        '<div class="gg-tags__filter" role="search">'
        '<div class="gg-tags__tools">'
        '<label class="gg-searchbar gg-tags__field"><svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/>'
        '<path d="m20 20-3.5-3.5"/></svg><span class="md-visually-hidden">筛选标签</span>'
        f'<input type="search" placeholder="筛选 {len(tags)} 个标签" autocomplete="off" data-gg-tag-search></label>'
        '<div class="gg-button-group" role="group" aria-label="排序">'
        '<button type="button" aria-pressed="true" data-gg-sort="count">按数量</button>'
        '<button type="button" aria-pressed="false" data-gg-sort="name">按名称</button>'
        '</div></div>'
        f'<ul class="gg-tags__chips">{chips}</ul>'
        '<button type="button" class="gg-text-btn gg-tags__clear" data-gg-tag-clear hidden>清除筛选</button>'
        '</div>'
        f'<div class="gg-tags__lists">{"".join(lists)}</div>'
        '</div>')
    PAGE.write_text(html[:start] + page + html[end:], encoding="utf-8")
    print(f"tags_page: {len(tags)} tags")


if __name__ == "__main__":
    main()
