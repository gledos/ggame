"""Write site/pagefind/titles.json: Pagefind result id -> page title.

Pagefind ranks by term frequency and gives little extra weight to a match in the
title, so docs/js/search.js re-ranks results by title. A result's id is the name
of its fragment file, which holds the page title; reading them here lets the
search box rank without downloading a fragment per result.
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
    titles[fragment.stem] = page["meta"].get("title", "")
if not titles:
    raise SystemExit("pagefind_titles: no fragments found; did Pagefind run?")
(site / "pagefind" / "titles.json").write_text(
    json.dumps(titles, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"pagefind_titles: {len(titles)} titles")
