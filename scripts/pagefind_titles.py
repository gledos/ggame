"""Write site/pagefind/titles.json: Pagefind result id -> [page title, alias, ...].

Pagefind ranks by term frequency and gives little extra weight to a match in the
title, so docs/js/search.js re-ranks results by title. A result's id is the name
of its fragment file, which holds the page title; reading them here lets the
search box rank without downloading a fragment per result. Aliases come from
the page's `search_aliases` front matter (overrides/partials/path.html).
"""
import gzip
import json
from pathlib import Path

site = Path(__file__).resolve().parents[1] / "site"
HEADER = b"pagefind_dcd"   # Pagefind's marker before the JSON in each fragment

titles = {}
for fragment in sorted((site / "pagefind" / "fragment").glob("*.pf_fragment")):
    data = gzip.decompress(fragment.read_bytes())
    if not data.startswith(HEADER):
        raise SystemExit(f"pagefind_titles: unexpected fragment format in {fragment.name}")
    page = json.loads(data[len(HEADER):])
    aliases = page["meta"].get("aliases", "")
    titles[fragment.stem] = [page["meta"].get("title", ""), *filter(None, aliases.split("|"))]
if not titles:
    raise SystemExit("pagefind_titles: no fragments found; did Pagefind run?")
(site / "pagefind" / "titles.json").write_text(
    json.dumps(titles, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"pagefind_titles: {len(titles)} titles")
