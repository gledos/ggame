"""站点地图和首页的规范地址。Zensical 生成的 site/sitemap.xml 改写成两份：

- sitemap-full.xml：给搜索引擎，robots.txt 指向它。带 <lastmod>，取自 front matter 的 date（北京时间）；
  文件夹的 index 页还算上下面最新的条目，首页算上全站最新的，因为它们的「最近更新」会跟着变。
  不含 catalog.html：标题索引只用于导航。
- sitemap.xml：给主题用，只有地址。navigation.instant 在每位新访客打开第一页时都会下载这个固定文件名，
  用来判断哪些链接走局部更新。完整版 gzip 后约 30 KB，比页面本身还大，精简后约 20 KB，仍是合法的站点地图。

首页的地址写成站点根目录：Zensical 写的是 /index.html（use_directory_urls 关着），搜索引擎会把它和 / 当成两个网址。
首页的 <link rel="canonical"> 一起改，og:url 在 overrides/main.html 里。
"""
from datetime import datetime
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from wiki_content import DOCS, read_meta

from .site import BuildError

LOC = re.compile(r"(<loc>([^<]+)</loc>)(\s*<lastmod>[^<]*</lastmod>)?")
CATALOG = re.compile(r"<url>\s*<loc>https://[^/]+/catalog\.html</loc>.*?</url>\s*", re.S)


def page_date(path):
    value = (read_meta(path) or {}).get("date")
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace(" ", "T")).replace(tzinfo=None)
    except ValueError:
        return None


def last_modified():
    """docs/ 里的 .md → 它的网页最后变动的时间。"""
    dates = {path: date for path in DOCS.rglob("*.md") if (date := page_date(path))}
    newest = dict(dates)
    for path, date in dates.items():
        for folder in path.relative_to(DOCS).parents:
            index = DOCS / folder / "index.md"
            newest[index] = max(newest.get(index, date), date)
    return newest


def add_lastmod(xml, dates):
    def lastmod(match):
        relative = unquote(urlsplit(match[2]).path).lstrip("/") or "index.html"
        date = dates.get(DOCS / Path(relative).with_suffix(".md"))
        return f"{match[1]}\n        <lastmod>{date:%Y-%m-%dT%H:%M:%S}+08:00</lastmod>" if date else match[1]

    return LOC.sub(lastmod, xml)


def slim(xml):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{match[2]}</loc></url>\n" for match in LOC.finditer(xml))
            + "</urlset>\n")


def replace_once(text, old, new, where):
    if text.count(old) != 1:
        raise BuildError(f"{where}里应该正好有一处 {old}，找到 {text.count(old)} 处")
    return text.replace(old, new)


def run(site):
    file = site.root / "sitemap.xml"
    index = f"{site.url}index.html"
    xml = add_lastmod(file.read_text(encoding="utf-8"), last_modified())
    xml = replace_once(xml, f"<loc>{index}</loc>", f"<loc>{site.url}</loc>", "站点地图")
    excluded = {site.url + page.path for page in site if page.no_crawl}
    xml = re.sub(r"<url>\s*<loc>([^<]+)</loc>.*?</url>\s*",
                 lambda m: "" if unquote(m[1]) in excluded else m[0], xml, flags=re.S)
    home = site["index.html"]
    home.html = replace_once(home.html, f'<link rel="canonical" href="{index}"', f'<link rel="canonical" href="{site.url}"', "首页")
    (site.root / "sitemap-full.xml").write_text(CATALOG.sub("", xml), encoding="utf-8")
    file.write_text(slim(xml), encoding="utf-8")
    return f"{len(LOC.findall(xml))} 个地址，{xml.count('<lastmod>')} 个有更新时间"
