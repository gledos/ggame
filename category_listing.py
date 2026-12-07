"""Render the wiki's category indexes from page front matter during a Zensical build."""
from html import escape
from pathlib import Path
import re
from urllib.parse import quote

import yaml
from pymdownx.slugs import slugify
from markdown.extensions import Extension
from markdown.preprocessors import Preprocessor

DOCS = Path(__file__).resolve().parent / "docs"
MARKER = re.compile(r"^(>\s*)?\{\{ blog_content ([\w-]+) \}\}\s*$")


def render_listing(category):
    folder = DOCS / category
    entries = []
    for path in sorted(folder.rglob("*.md")):
        with path.open(encoding="utf-8") as source:
            if source.readline().strip() != "---":
                continue
            header = []
            for line in source:
                if line.strip() == "---":
                    break
                header.append(line)
        meta = yaml.safe_load("".join(header)) or {}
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
