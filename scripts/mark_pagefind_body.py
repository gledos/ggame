"""Mark each page's <article> as Pagefind's indexing root before Pagefind runs.

Zensical's article template is compiled into the package, so the attribute is added
to the built HTML. A wrapper <div> in overrides/partials/content.html would break the
theme's direct-child rules such as `.md-content__inner>pre`. Pages without the article
(redirect stubs from mkdocs-redirects) and the 404, catalog and tags pages (lists of other pages' titles) are left unmarked, so Pagefind
skips them.
"""
from pathlib import Path

site = Path(__file__).resolve().parents[1] / "site"
ARTICLE = '<article class="md-content__inner md-typeset">'
MARKED = '<article class="md-content__inner md-typeset" data-pagefind-body>'

marked = 0
for page in site.rglob("*.html"):
    if page in (site / "404.html", site / "catalog.html", site / "tags.html"):
        continue
    html = page.read_text(encoding="utf-8")
    if html.count(ARTICLE) == 1:
        page.write_text(html.replace(ARTICLE, MARKED), encoding="utf-8")
        marked += 1
if not marked:
    raise SystemExit(f"mark_pagefind_body: no page contains {ARTICLE}")
print(f"mark_pagefind_body: {marked} pages marked for Pagefind")
