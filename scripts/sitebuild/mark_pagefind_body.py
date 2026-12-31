"""Mark each page's <article> as Pagefind's indexing root before Pagefind runs.

Zensical's article template is compiled into the package, so the attribute is added
to the built HTML. A wrapper <div> in overrides/partials/content.html would break the
theme's direct-child rules such as `.md-content__inner>pre`. Pages without the article
(redirect stubs from mkdocs-redirects) and the 404, catalog and tags pages (lists of other pages' titles) are left unmarked, so Pagefind
skips them.

Pages inside a section also get the Pagefind filter `section` (the top-level folder name),
used by the search box on section index pages (docs/js/search.js).
"""
from html import escape

from .site import BuildError

ARTICLE = '<article class="md-content__inner md-typeset">'
MARKED = '<article class="md-content__inner md-typeset" data-pagefind-body{}>'
UNLISTED = {"404.html", "catalog.html", "tags.html"}


def run(site):
    marked = 0
    for page in site:
        if page.no_crawl or page.path in UNLISTED or page.html.count(ARTICLE) != 1:
            continue
        folder, nested, _ = page.path.partition("/")
        section = f' data-pagefind-filter="section:{escape(folder)}"' if nested else ""
        page.html = page.html.replace(ARTICLE, MARKED.format(section))
        marked += 1
    if not marked:
        raise BuildError(f"没有网页含有 {ARTICLE}，主题的模板可能变了")
    return f"{marked} 页参与搜索"
