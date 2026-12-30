"""Clean up the full-text RSS and JSON feeds after the build.

The rss plugin writes each page's rendered HTML into the feeds as is. Two things
in that HTML are fine on the site but wrong in a feed reader:

- Relative links and image addresses (../rule/….html) are resolved against the
  feed's address, not the page's, so they lead nowhere. They are made absolute
  against the item's own page address. Links to a place on the same page (#fn:…)
  are left alone: readers keep them inside the item.
- HTML comments (maintenance notes such as <!-- 2026-12-07 SEO：… -->) are
  invisible on the site but still ship in the feed. They are removed.

The feeds hold their own copy of each page, so no other step affects them.
"""
from html import escape, unescape
from pathlib import Path
from urllib.parse import unquote, urljoin
import json
import re

from .site import BuildError

COMMENT = re.compile(r"<!--.*?-->", re.S)
URL_ATTR = re.compile(r'(\s(?:href|src|poster)=")([^"]*)(")')
SKIP = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", re.I)


def fix_html(html: str, page_url: str) -> tuple[str, int]:
    html = COMMENT.sub("", html)
    count = 0

    def absolute(match):
        nonlocal count
        url = match[2]
        # Zensical 0.1.7 起会把页内锚点也补成完整网址，改回 #…，在阅读器里仍跳到本条内。
        page, _, anchor = unescape(url).partition("#")
        if anchor and page == page_url:
            return match[1] + escape("#" + anchor, quote=True) + match[3]
        if not url or SKIP.match(url):
            return match[0]
        count += 1
        return match[1] + escape(urljoin(page_url, unescape(url)), quote=True) + match[3]

    return URL_ATTR.sub(absolute, html), count


def fix_rss(path: Path, excluded=frozenset()) -> int:
    xml = path.read_text(encoding="utf-8")
    total = 0

    def item(match):
        nonlocal total
        block = match[0]
        link = re.search(r"<link>(.*?)</link>", block, re.S)
        if not link:
            return block

        if unquote(unescape(link[1].strip())) in excluded:
            return ""

        def description(m):
            nonlocal total
            html, n = fix_html(unescape(m[2]), unescape(link[1].strip()))
            total += n
            return m[1] + escape(html, quote=False) + m[3]

        return re.sub(r"(<description>)(.*?)(</description>)", description, block, flags=re.S)

    xml = re.sub(r"<item>.*?</item>", item, xml, flags=re.S)
    path.write_text(xml, encoding="utf-8")
    return total


def fix_json(path: Path, excluded=frozenset()) -> int:
    feed = json.loads(path.read_text(encoding="utf-8"))
    total = 0
    feed["items"] = [item for item in feed["items"] if unquote(item.get("url") or "") not in excluded]
    for entry in feed["items"]:
        page_url = entry.get("url")
        if not page_url:
            continue
        for key in ("content_html", "summary"):
            if isinstance(entry.get(key), str):
                entry[key], n = fix_html(entry[key], page_url)
                total += n
    path.write_text(json.dumps(feed, ensure_ascii=False, indent=2), encoding="utf-8")
    return total


def run(site):
    feeds = sorted(site.root.glob("feed_rss_*.xml")) + sorted(site.root.glob("feed_json_*.json"))
    if not feeds:
        raise BuildError("site/ 里没有订阅文件，检查 mkdocs.yml 的 rss 设置")
    excluded = {site.url + page.path for page in site if page.no_crawl}
    count = sum(fix_rss(path, excluded) if path.suffix == ".xml" else fix_json(path, excluded) for path in feeds)
    return f"{len(feeds)} 份订阅，{count} 个站内地址改为完整网址"
