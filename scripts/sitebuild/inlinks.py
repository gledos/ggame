"""从最终的文章 HTML 统计正文入链。报告留在工作树，不随站点发布。"""
import csv
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urljoin, urlsplit

from wiki_content import DOCS, entry_pages

from .redirects import page_aliases
from .site import BuildError, split_article

AFTER = ("reading_curtain",)


class Links(HTMLParser):
    """正文中的自动列表和子条目卡片不能代替手写链接。"""

    def __init__(self):
        super().__init__()
        self.skip = []
        self.hrefs = set()

    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag == self.skip[-1]:
                self.skip.append(tag)
            return
        if tag in {"nav", "template"} or (
            tag == "div" and "category-listing" in (dict(attrs).get("class") or "").split()
        ):
            self.skip.append(tag)
        elif tag == "a":
            href = dict(attrs).get("href")
            if href and not href.startswith(("#", "?")):
                self.hrefs.add(href)

    def handle_endtag(self, tag):
        if self.skip and self.skip[-1] == tag:
            self.skip.pop()


def targets(html, base, source, aliases):
    parts = split_article(html)
    if not parts:
        raise BuildError(f"{source} 没有正文，无法统计入链")
    links = Links()
    links.feed(parts[1])
    links.close()
    origin = urlsplit(base).netloc
    for href in links.hrefs:
        url = urlsplit(urljoin(base + source, href))
        if url.scheme not in ("http", "https") or url.netloc != origin:
            continue
        path = unquote(url.path).lstrip("/")
        target = aliases.get(path, path).partition("#")[0]
        if target != source:
            yield target


def run(site):
    aliases = page_aliases(site)
    incoming = {}
    for file in entry_pages():
        path = file.relative_to(DOCS).with_suffix(".html").as_posix()
        if not site[path].no_crawl:
            incoming[path] = set()

    for source in incoming:
        for target in targets(site[source].html, site.url, source, aliases):
            if target in incoming:
                incoming[target].add(source)

    report = site.root.parent / ".cache" / "inlinks.csv"
    report.parent.mkdir(exist_ok=True)
    with report.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["条目", "来源条目数", "来源条目"])
        for path, sources in sorted(incoming.items(), key=lambda item: (len(item[1]), item[0])):
            writer.writerow([path, len(sources), " | ".join(sorted(sources))])
    missing = sorted(path for path, sources in incoming.items() if not sources)
    with report.with_name("no-inlinks.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["栏目", "条目路径", "线上网址"])
        for path in missing:
            writer.writerow([path.split("/")[0], path, site.url + quote(path)])
    count = len(missing)
    return f"{len(incoming)} 篇中有 {count} 篇没有其他条目正文链接，见 .cache/inlinks.csv"
