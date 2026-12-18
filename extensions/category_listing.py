"""Render the wiki's category indexes from page front matter during a Zensical build."""
from html import escape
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
    """草稿：文件名以 _ 开头（与 mkdocs.yml 的 draft_docs 一致），不进任何列表。"""
    return path.name.startswith("_")


def render_recent(limit):
    """Newest dated entries across all category folders, for the home page."""
    entries = []
    for path in DOCS.glob("*/**/*.md"):
        if path.name == "index.md" or is_draft(path):
            continue
        meta = read_meta(path)
        if not meta or meta.get("exclude_from_blog") or not meta.get("date"):
            continue
        entries.append((str(meta["date"]), path, meta))
    entries.sort(key=lambda entry: entry[0], reverse=True)
    cards = []
    for date, path, meta in entries[:limit]:
        relative = path.relative_to(DOCS)
        section_meta = read_meta(DOCS / relative.parts[0] / "index.md") or {}
        section = escape(str(section_meta.get("title") or relative.parts[0]))
        title = escape(str(meta.get("title_full") or meta.get("title") or path.stem))
        url = quote(relative.with_suffix(".html").as_posix())
        desc = escape(str(meta.get("description") or ""))
        day = escape(date.partition("T")[0])
        cards.append(f'<div class="blog-post"><small class="post-section">{section}</small>'
                     f'<h3><a href="{url}">{title}</a></h3><p>{desc}</p>'
                     f'<small>更新时间：<time datetime="{escape(date)}">{day}</time></small></div>')
    return ('<div class="category-listing recent-updates"><div data-blog-page="1">'
            + "".join(cards) + '</div></div>')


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
            f'<a href="../tags.html#{quote(slugify(case="lower")(str(tag), "-"))}">'
            f'<code>#{escape(str(tag))}</code></a> ' for tag in meta.get("tags") or []
        )
        desc = escape(str(meta.get("description") or ""))
        entries.append((date, f'<div class="blog-post"><h3><a href="{url}">{title}</a></h3>'
                              f'<div class="post-tags">{tags}</div><p>{desc}</p>'
                              f'<small>更新时间：<time>{escape(date)}</time></small></div>'))
    entries.sort(key=lambda entry: entry[0], reverse=True)
    groups = []
    links = []
    for start in range(0, len(entries), 50):
        number = start // 50 + 1
        cards = "".join(card for _, card in entries[start:start + 50])
        groups.append(f'<div data-blog-page="{number}">{cards}</div>')
        links.append(f'<a href="#blog-p{number}">{number}</a>')
    nav = '<nav aria-label="条目分页">' + " ".join(links) + '</nav>' if len(links) > 1 else ''
    return '<div class="category-listing">' + "".join(groups) + nav + '</div>'


class CategoryListings(Preprocessor):
    def run(self, lines):
        for index, line in enumerate(lines):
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
