"""Write site/pagefind/titles.json for docs/js/search.js.

- pages: Pagefind result id -> [title, [aliases], [tags]]. Pagefind ranks by term
  frequency and gives little extra weight to a match in the title, so the search
  box re-ranks results by title. A result's id is the name of its fragment file,
  which holds the page title; reading them here lets the search box rank without
  downloading a fragment per result. Aliases come from the page's `search_aliases`
  front matter (overrides/partials/path.html).
- synonyms: groups from scripts/sitebuild/search-synonyms.txt -> [[terms], [ids of pages that contain
  any of them]]. Pagefind splits "Wi-Fi" into "wi" and "fi" and also returns pages
  that merely contain both; the id list lets the search box drop those.
- sections: result id -> [[heading text, anchor id, aliases…]]. A query equal to one
  of these goes straight to that section. Holds the headings of top-level section index
  pages (short entries are merged there), and any heading elsewhere with a
  `data-search-aliases` attribute. In an ordinary article the page itself is the
  subject, so its other headings are left out; that also keeps the table small.
"""
from collections import Counter
import gzip
import html
import json
from pathlib import Path
import re
from urllib.parse import unquote

from .site import BuildError

AFTER = ("pagefind_index",)
HEADER = b"pagefind_dcd"   # Pagefind's marker before the JSON in each fragment

HEADING = re.compile(r"<h([2-4])\b([^>]*)>(.*?)</h\1>", re.S)


def attribute(attributes, name):
    match = re.search(rf'\b{name}="([^"]*)"', attributes)
    return html.unescape(match[1]) if match else ""


def synonyms():
    """[terms, pattern, []] per group; the list collects the ids of matching pages."""
    groups = []
    for line in Path(__file__).with_name("search-synonyms.txt").read_text(encoding="utf-8").splitlines():
        terms = [term.strip() for term in line.split("#")[0].split(",") if term.strip()]
        if len(terms) > 1:
            # 英文写法要从词首开始：car 不算在 oscar 里
            pattern = "|".join(("(?<![a-z0-9])" if term[0].isascii() else "") + re.escape(term.lower()) for term in terms)
            groups.append((terms, re.compile(pattern), []))
    return groups


def headings(site, url):
    """[text, anchor id, aliases…] of the headings that a query may jump to."""
    path = unquote(url).lstrip("/")
    source = site[path + "index.html" if not path or path.endswith("/") else path].html
    article = source.split("data-pagefind-body", 1)[1].split("</article>", 1)[0]
    is_index = path.count("/") == 1 and path.endswith("/")   # 只算第一层的板块首页；更深的（如 company/Apple/）本身就是条目
    for _, attributes, inner in HEADING.findall(article):
        inner = re.sub(r'<a\b[^>]*headerlink.*?</a>|<sup\b.*?</sup>|<[^>]+>', "", inner, flags=re.S)
        aliases = [alias.strip() for alias in attribute(attributes, "data-search-aliases").split(",") if alias.strip()]
        anchor = attribute(attributes, "id")
        if anchor and (is_index or aliases):
            yield [" ".join(html.unescape(inner).split()), anchor, *aliases]


def run(site):
    groups = synonyms()
    pages = {}
    sections = {}
    for fragment in sorted((site.root / "pagefind" / "fragment").glob("*.pf_fragment")):
        data = gzip.decompress(fragment.read_bytes())
        if not data.startswith(HEADER):
            raise BuildError(f"{fragment.name} 的格式变了，Pagefind 可能升级过")
        page = json.loads(data[len(HEADER):])
        title = page["meta"].get("title", "")
        aliases = [alias for alias in page["meta"].get("aliases", "").split("|") if alias]
        pages[fragment.stem] = [title, aliases, page["filters"].get("tag", [])]
        sections[fragment.stem] = list(headings(site, page["url"]))
        text = f"{title}\n{page['content']}".replace("\u200b", "").lower()   # Pagefind 在中文词之间插了零宽空格
        for _, pattern, ids in groups:
            if pattern.search(text):
                ids.append(fragment.stem)
    if not pages:
        raise BuildError("site/pagefind/ 里没有索引，Pagefind 可能没有运行")
    # 「简介」「条目清单」这类多个板块首页都有的小标题不收，除非写了别名
    shared = Counter(text for items in sections.values() for text in {item[0] for item in items})
    sections = {stem: kept for stem, items in sections.items()
                if (kept := [item for item in items if len(item) > 2 or shared[item[0]] == 1])}
    (site.root / "pagefind" / "titles.json").write_text(
        json.dumps({"pages": pages, "synonyms": [[terms, ids] for terms, _, ids in groups], "sections": sections},
                   ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return (f"{len(pages)} 个标题，{sum(map(len, sections.values()))} 个小标题，同义词 "
            + "、".join(f"{'/'.join(terms)} {len(ids)} 页" for terms, _, ids in groups))
