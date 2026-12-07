"""Use the site root, not /index.html, as the home page's canonical address.

Zensical writes canonical_url as site_url + "index.html" (use_directory_urls is off).
Search engines treat / and /index.html as two URLs; this points both the home
page's <link rel="canonical"> and its sitemap entry at the root. og:url is set in
overrides/main.html.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
site_url = re.search(r"^site_url:\s*(\S+)", (ROOT / "mkdocs.yml").read_text(encoding="utf-8"), re.M)[1]
site_url = site_url.rstrip("/") + "/"
old, new = f"{site_url}index.html", site_url

home = SITE / "index.html"
html = home.read_text(encoding="utf-8")
html, n_html = re.subn(rf'(<link rel="canonical" href="){re.escape(old)}(")', rf"\g<1>{new}\g<2>", html)
home.write_text(html, encoding="utf-8")

sitemap = SITE / "sitemap.xml"
xml = sitemap.read_text(encoding="utf-8")
xml, n_xml = re.subn(rf"<loc>{re.escape(old)}</loc>", f"<loc>{new}</loc>", xml)
sitemap.write_text(xml, encoding="utf-8")

if n_html != 1 or n_xml != 1:
    raise SystemExit(f"homepage_canonical: expected one replacement each, got html={n_html} sitemap={n_xml}")
print(f"home page canonical: {new}")
