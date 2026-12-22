"""Write site/pagefind/titles.json for docs/js/search.js.

- pages: Pagefind result id -> [title, [aliases], [tags]]. Pagefind ranks by term
  frequency and gives little extra weight to a match in the title, so the search
  box re-ranks results by title. A result's id is the name of its fragment file,
  which holds the page title; reading them here lets the search box rank without
  downloading a fragment per result. Aliases come from the page's `search_aliases`
  front matter (overrides/partials/path.html).
- synonyms: groups from scripts/search-synonyms.txt -> [[terms], [ids of pages that contain
  any of them]]. Pagefind splits "Wi-Fi" into "wi" and "fi" and also returns pages
  that merely contain both; the id list lets the search box drop those.
"""
import gzip
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
site = root / "site"
HEADER = b"pagefind_dcd"   # Pagefind's marker before the JSON in each fragment

groups = []
for line in (Path(__file__).with_name("search-synonyms.txt")).read_text(encoding="utf-8").splitlines():
    terms = [term.strip() for term in line.split("#")[0].split(",") if term.strip()]
    if len(terms) > 1:
        # 英文写法要从词首开始：car 不算在 oscar 里
        pattern = "|".join(("(?<![a-z0-9])" if term[0].isascii() else "") + re.escape(term.lower()) for term in terms)
        groups.append((terms, re.compile(pattern), []))

pages = {}
for fragment in sorted((site / "pagefind" / "fragment").glob("*.pf_fragment")):
    data = gzip.decompress(fragment.read_bytes())
    if not data.startswith(HEADER):
        raise SystemExit(f"pagefind_titles: unexpected fragment format in {fragment.name}")
    page = json.loads(data[len(HEADER):])
    title = page["meta"].get("title", "")
    aliases = [alias for alias in page["meta"].get("aliases", "").split("|") if alias]
    pages[fragment.stem] = [title, aliases, page["filters"].get("tag", [])]
    text = f"{title}\n{page['content']}".replace("\u200b", "").lower()   # Pagefind 在中文词之间插了零宽空格
    for _, pattern, ids in groups:
        if pattern.search(text):
            ids.append(fragment.stem)
if not pages:
    raise SystemExit("pagefind_titles: no fragments found; did Pagefind run?")
(site / "pagefind" / "titles.json").write_text(
    json.dumps({"pages": pages, "synonyms": [[terms, ids] for terms, _, ids in groups]},
               ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"pagefind_titles: {len(pages)} titles, " + ", ".join(f"{'/'.join(t)} {len(i)} pages" for t, _, i in groups))
