# /// script
# requires-python = ">=3.12"
# dependencies = ["PyYAML==6.0.4"]
# ///
"""Check the generated Wiki before uploading its GitHub Pages artifact."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

import yaml


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class PageHead(HTMLParser):
    def __init__(self):
        super().__init__()
        self.descriptions = []
        self.canonical = None
        self.author = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("name") == "description":
            self.descriptions.append(attrs.get("content", "").strip())
        if tag == "meta" and attrs.get("name") == "author":
            self.author = attrs.get("content")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href")


def main():
    config = yaml.load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    domain = (ROOT / "docs/CNAME").read_text().strip()
    for name in ("index.html", "404.html", "search.json", "feed_rss_updated.xml", "llms.txt", "llms-pages.txt", "robots.txt", "ads.txt", "CNAME"):
        if not (SITE / name).is_file():
            raise SystemExit(f"Missing site/{name}")
    if (SITE / "CNAME").read_text().strip() != domain:
        raise SystemExit("Unexpected custom domain in site/CNAME")

    pages = ElementTree.parse(SITE / "sitemap.xml").findall(".//{*}loc")
    if not pages:
        raise SystemExit("Empty sitemap")
    descriptions = {}
    errors = []
    for loc in pages:
        url = loc.text
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc != domain:
            errors.append(f"Unexpected sitemap address: {url}")
            continue
        path = unquote(parsed.path).lstrip("/")
        file = SITE / (path + "index.html" if not path or path.endswith("/") else path)
        if not file.is_file():
            errors.append(f"Missing HTML: {path}")
            continue
        if not file.with_suffix(".md").is_file():
            errors.append(f"Missing public Markdown: {path}")
        source = ROOT / "docs" / file.relative_to(SITE).with_suffix(".md")
        if not source.is_file():
            errors.append(f"No Markdown source: {path}")
            continue
        text = source.read_text(encoding="utf-8")
        opening, separator, rest = text.partition("\n")
        front, closing, _ = rest.partition("\n---\n")
        if opening != "---" or not separator or not closing:
            errors.append(f"Missing front matter: {source}")
            continue
        meta = yaml.safe_load(front) or {}
        head = PageHead()
        head.feed(file.read_text(encoding="utf-8").partition("</head>")[0])
        if head.canonical != url:
            errors.append(f"Canonical differs from sitemap: {path}")
        if len(head.descriptions) != 1 or not head.descriptions[0]:
            errors.append(f"Missing or repeated description tag: {path}")
            continue
        description = head.descriptions[0]
        if description != meta.get("description"):
            errors.append(f"Rendered description differs from source: {path}")
        if head.author != (meta.get("author") or config["site_author"]):
            errors.append(f"Unexpected author: {path}")
        if description in descriptions:
            errors.append(f"Duplicate description: {path} and {descriptions[description]}")
        descriptions[description] = path
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked {len(pages)} sitemap URLs, canonical links and unique descriptions.")


if __name__ == "__main__":
    main()
