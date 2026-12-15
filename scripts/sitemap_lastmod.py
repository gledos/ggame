"""Add <lastmod> to the built sitemap from each page's front matter `date`.

An index page also counts the newest entry below it, and the home page the
newest entry of the whole site, because their "最近更新" lists change with them.
Dates in front matter are local time (UTC+8).
"""
from datetime import datetime
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITEMAP = ROOT / "site" / "sitemap.xml"
LOC = re.compile(r"(<loc>([^<]+)</loc>)(\s*<lastmod>[^<]*</lastmod>)?")


def page_date(path):
    with path.open(encoding="utf-8") as source:
        if source.readline().strip() != "---":
            return None
        header = []
        for line in source:
            if line.strip() == "---":
                break
            header.append(line)
    meta = yaml.safe_load("".join(header)) or {}
    value = meta.get("date")
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace(" ", "T")).replace(tzinfo=None)
    except ValueError:
        return None


def main():
    dates = {path: page_date(path) for path in DOCS.rglob("*.md")}
    newest = {}
    for path, date in dates.items():
        if date is None:
            continue
        for folder in path.relative_to(DOCS).parents:
            index = DOCS / folder / "index.md"
            if index != path and (index not in newest or date > newest[index]):
                newest[index] = date

    def lastmod(match):
        loc = match[2]
        relative = unquote(urlsplit(loc).path).lstrip("/") or "index.html"
        source = DOCS / Path(relative).with_suffix(".md")
        candidates = [d for d in (dates.get(source), newest.get(source)) if d]
        if not candidates:
            return match[1]
        stamp = max(candidates).strftime("%Y-%m-%dT%H:%M:%S+08:00")
        return f"{match[1]}\n        <lastmod>{stamp}</lastmod>"

    text = SITEMAP.read_text(encoding="utf-8")
    text, count = LOC.subn(lastmod, text)
    SITEMAP.write_text(text, encoding="utf-8")
    print(f"sitemap: {text.count('<lastmod>')} of {count} URLs have lastmod")


if __name__ == "__main__":
    main()
