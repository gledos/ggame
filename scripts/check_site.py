# /// script
# requires-python = ">=3.12"
# dependencies = ["PyYAML==6.0.4"]
# ///
"""检查构建好的网站（site/），通过后才发布到 Cloudflare。报错写明出错的页面和改法。"""
from html.parser import HTMLParser
from pathlib import Path
import html
import json
import re
import subprocess
import unicodedata
from urllib.parse import unquote, urljoin, urlsplit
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


class SideNav(HTMLParser):
    """读侧栏导航里 nav-lazy.js 要用到的两种地方：收起的文件夹（li[data-gg-path]）和截断的列表（ul[data-gg-lo]）。"""

    def __init__(self):
        super().__init__()
        self.stack = []        # 打开着的元素：[标签, 属性]
        self.folders = []      # [编号, 标题, 链接]
        self.windows = []      # [编号, lo, hi, [标题…]]
        self.title = None      # 正在读的标题：[目标列表, 文字片段]

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        parent = self.stack[-1] if self.stack else None
        if tag == "li" and "data-gg-path" in attrs:
            self.folders.append([attrs["data-gg-path"], None, None])
        if tag == "a" and parent and parent[0] == "li" and "data-gg-path" in parent[1] and self.folders[-1][2] is None:
            self.folders[-1][2] = attrs.get("href")
        if tag == "ul" and "data-gg-lo" in attrs:
            self.windows.append([attrs["data-gg-path"], int(attrs["data-gg-lo"]), int(attrs["data-gg-hi"]), []])
            attrs["gg-window"] = len(self.windows) - 1
        if tag == "li" and parent and parent[0] == "ul" and "gg-window" in parent[1] and "gg-nav-more" not in attrs.get("class", ""):
            attrs["gg-item"] = parent[1]["gg-window"]
        if tag == "span" and "md-ellipsis" in attrs.get("class", "").split() and self.title is None:
            # 标题记到最近的 li 上：收起的文件夹、截断列表的一项，或两者都是
            targets = []
            for name, item in reversed(self.stack):
                if name != "li":
                    continue
                if "data-gg-path" in item and not item.get("gg-read-folder"):
                    item["gg-read-folder"] = True
                    targets.append(("folder", len(self.folders) - 1))
                if "gg-item" in item and not item.get("gg-read"):
                    item["gg-read"] = True
                    targets.append(("window", item["gg-item"]))
                break
            if targets:
                self.title = [targets, []]
                attrs["gg-title"] = True
        if tag not in ("input", "br", "img", "meta", "link"):
            self.stack.append([tag, attrs])

    def handle_endtag(self, tag):
        while self.stack:
            name, attrs = self.stack.pop()
            if attrs.get("gg-title") and self.title:
                targets, parts = self.title
                text = " ".join("".join(parts).split())
                for kind, number in targets:
                    if kind == "folder":
                        self.folders[number][1] = text
                    else:
                        self.windows[number][3].append(text)
                self.title = None
            if name == tag:
                break

    def handle_data(self, data):
        if self.title:
            self.title[1].append(data)


SAFE_NAME = re.compile(r"(?![-.])[\w.-]+")
OLD_NAMES = ROOT / "scripts/old_filenames.txt"


def check_names(paths, old, errors):
    """文件名会用在命令行、Markdown 链接、网址和存档里，新文件只用安全的字符。以 . 开头的是设置文件，不查。"""
    for path in sorted(unicodedata.normalize("NFC", path) for path in paths):
        parts = path.split("/")
        if path in old or parts[-1].startswith("."):
            continue
        if bad := [part for part in parts if not SAFE_NAME.fullmatch(part)]:
            errors.append(f"docs/{path}：「{bad[0]}」里有不能用的符号。文件和文件夹名只用文字、数字、_、-、.，不以 - 或 . 开头，其它符号换成 _；见 docs/mkdocs/新建页面.md 的「标题和文件名」。")


# 排成时间线的格子以 <ol> 开头。还以这些写法开头的，就是写错后原样显示出来的
TIMELINE_LEFTOVER = re.compile(
    r"(?:<?(?:\.\.\.|[-=:w])|x)?(?:(?:FD|[CFBRDEN])[+-]?(?:\(|（\d{4})|[(（][^()（）]*[)）](?:[-=:w]>|[-=]))"
    r"|(?:<[-=:w]|\.\.\.|[=:wx])\d{4}"
    r"|\d{4}(?:-\d\d){0,2}(?:[-=:w]>|[=~])", re.I)


def check_timeline(rel, page, errors):
    """信息框里的时间线写错时会退回原表格，符号直接露给读者（extensions/infobox_timeline.py）。"""
    for table in re.findall(r'class="infobox">\s*(<table.*?</table>)', page, re.S):
        field = ""
        for row in re.findall(r"<tr>(.*?)</tr>", table, re.S):
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
            if len(cells) != 2:
                continue
            name, value = (" ".join(html.unescape(re.sub(r"<[^>]+>", "", c)).split()) for c in cells)
            field = name or field
            if value and (not name or TIMELINE_LEFTOVER.match(value)):
                errors.append(f"{rel}：信息框「{field}」的时间线有误，没有排出来：{value[:40]}。检查日期后有没有空格、括号是不是半角、字母是不是大写，写法见 docs/mkdocs/元数据侧边栏.md 的「时间线」。")


def nav_node(cache, path):
    """按 __nav_3_2_5 这样的编号在 site/nav/*.json 里找节点。"""
    parts = [int(n) for n in path.removeprefix("__nav_").split("_")]
    if parts[0] not in cache:
        file = SITE / "nav" / f"{parts[0]}.json"
        cache[parts[0]] = json.loads(file.read_text(encoding="utf-8")) if file.is_file() else None
    node = cache[parts[0]]
    for n in parts[1:]:
        node = node["c"][n - 1] if node and "c" in node and n <= len(node["c"]) else None
    return node


def first_url(node):
    index = next((c for c in node["c"] if c.get("x")), None)
    if index:
        return index["u"]
    while "c" in node:
        node = node["c"][0]
    return node["u"]


def check_nav(page, file, cache, errors):
    """侧栏里收起的文件夹、截断的列表，要和 site/nav/*.json 对得上，否则 nav-lazy.js 会补错。"""
    text = file.read_text(encoding="utf-8")
    start = text.find('<nav class="md-nav md-nav--primary"')
    end = text.find("md-sidebar--secondary", start)
    if start < 0:
        return
    nav = SideNav()
    nav.feed(text[start:end if end > 0 else None])
    hint = "（侧栏模板 overrides/partials/nav-item.html 和目录数据 nav-data.html 不一致，见 maintaining/页面加载和导航.md 的「侧栏导航按需加载」）"
    for path, title, href in nav.folders:
        node = nav_node(cache, path)
        if not node or "c" not in node:
            errors.append(f"{page}：侧栏的收起文件夹 {path}（{title}）在目录数据里找不到{hint}。")
        elif node["t"] != title:
            errors.append(f"{page}：侧栏的收起文件夹 {path} 叫「{title}」，目录数据里是「{node['t']}」{hint}。")
        elif href and unquote(urlsplit(urljoin("https://site/" + page, href)).path).lstrip("/") != unquote(first_url(node)):
            errors.append(f"{page}：侧栏的收起文件夹 {path}（{title}）链接和目录数据不一致{hint}。")
    for path, lo, hi, titles in nav.windows:
        node = nav_node(cache, path)
        if not node or "c" not in node or hi > len(node["c"]):
            errors.append(f"{page}：侧栏截断的列表 {path} 在目录数据里找不到或项数不够{hint}。")
            continue
        index = next((c for c in node["c"] if c.get("x")), None)
        expected = [c["t"] for c in node["c"][lo - 1:hi] if c is not index]
        if titles != expected:
            errors.append(f"{page}：侧栏截断的列表 {path} 的条目和目录数据不一致{hint}。")


def main():
    config = yaml.load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    domain = (ROOT / "docs/CNAME").read_text().strip()
    for name in ("index.html", "404.html", "pagefind/pagefind.js", "sitemap-full.xml", "pagefind/titles.json", "nav/2.json", "css/nav-icons.css", "feed_rss_updated.xml", "llms.txt", "llms-pages.txt", "robots.txt", "ads.txt", "CNAME"):
        if not (SITE / name).is_file():
            raise SystemExit(f"site/ 里缺少 {name}：先运行 ./build-preview.sh，构建失败时看它的报错。")
    if (SITE / "CNAME").read_text().strip() != domain:
        raise SystemExit("site/CNAME 的域名和 docs/CNAME 不一致：不要改 docs/CNAME。")

    pages = ElementTree.parse(SITE / "sitemap.xml").findall(".//{*}loc")
    public = ElementTree.parse(SITE / "sitemap-full.xml").findall(".//{*}loc")
    catalog = f"https://{domain}/catalog.html"
    urls = [loc.text for loc in pages]
    if urls.count(catalog) != 1 or [url for url in urls if url != catalog] != [loc.text for loc in public]:
        raise SystemExit("主题用的 sitemap.xml 应比 sitemap-full.xml 只多一个 catalog.html。")
    index = (SITE / "catalog.html").read_text(encoding="utf-8")
    if '<meta name="robots" content="noindex, follow">' not in index.partition("</head>")[0] or "data-pagefind-body" in index:
        raise SystemExit("catalog.html 应设置 noindex, follow，并从 Pagefind 排除。")
    if not pages:
        raise SystemExit("站点地图是空的：构建可能失败了，重新运行 ./build-preview.sh 看报错。")
    descriptions = {}
    errors = []
    nav_cache = {}
    for loc in pages:
        url = loc.text
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc != domain:
            errors.append(f"站点地图里有不属于本站的地址：{url}")
            continue
        path = unquote(parsed.path).lstrip("/")
        file = SITE / (path + "index.html" if not path or path.endswith("/") else path)
        if not file.is_file():
            errors.append(f"{path}：站点地图里有，但没有生成网页。")
            continue
        if not file.with_suffix(".md").is_file():
            errors.append(f"{path}：没有生成同名的 .md 文件（llmstxt 设置可能有误）。")
        source = ROOT / "docs" / file.relative_to(SITE).with_suffix(".md")
        if not source.is_file():
            errors.append(f"{path}：找不到 docs/ 里对应的 Markdown 源文件。")
            continue
        rel = source.relative_to(ROOT)
        text = source.read_text(encoding="utf-8")
        opening, separator, rest = text.partition("\n")
        front, closing, _ = rest.partition("\n---\n")
        if opening != "---" or not separator or not closing:
            errors.append(f"{rel}：开头缺少 front matter。第一行写 ---，接着写 title、description、date、dateCreated，再用一行 --- 结束；见 CONTRIBUTING.md 的「页面开头的字段」。")
            continue
        meta = yaml.safe_load(front) or {}
        if not str(meta.get("description") or "").strip():
            errors.append(f"{rel}：front matter 缺少 description。写一两句中文摘要：先说这是什么，再说本页记录了什么。")
            continue
        check_nav(path, file, nav_cache, errors)
        page = file.read_text(encoding="utf-8")
        check_timeline(rel, page, errors)
        head = PageHead()
        head.feed(page.partition("</head>")[0])
        if head.canonical != url:
            errors.append(f"{path}：canonical 地址和站点地图不一致（模板问题，见 MAINTAINING.md 的 SEO 一节）。")
        if len(head.descriptions) != 1 or not head.descriptions[0]:
            errors.append(f"{path}：网页里没有或有多个 description 标签（模板问题，见 MAINTAINING.md 的 SEO 一节）。")
            continue
        description = head.descriptions[0]
        if description != meta.get("description"):
            errors.append(f"{rel}：网页里的摘要和 front matter 的 description 不一致。description 只写纯文本，不写 Markdown，加双引号。")
        if head.author != (meta.get("author") or config["site_author"]):
            errors.append(f"{rel}：网页的作者和 front matter 的 author（或 mkdocs.yml 的 site_author）不一致。")
        if description in descriptions:
            errors.append(f"{rel}：description 和 {descriptions[description]} 的完全相同。每页的摘要要不同，写出本页独有的内容。")
        descriptions[description] = rel
    files = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                           cwd=ROOT / "docs", check=True, capture_output=True, encoding="utf-8").stdout.split("\0")
    check_names([f for f in files if f and (ROOT / "docs" / f).is_file()], set(OLD_NAMES.read_text(encoding="utf-8").splitlines()), errors)

    stray = [f.relative_to(ROOT).as_posix() for folder in ("docs/src", "docs/assets/search")
             for f in sorted((ROOT / folder).rglob("*"))
             if f.is_file() and f.name != ".DS_Store" and "[HD]" not in f.parts]
    for f in stray:
        errors.append(f"{f}：条目的图片、视频和横幅不放进仓库，上传到 media.gledos.science（见 .github/LIA-MEDIA.md）。")

    for feed in sorted(SITE.glob("feed_rss_*.xml")):
        text = html.unescape("".join(re.findall(r"<item>.*?</item>", feed.read_text(encoding="utf-8"), re.S)))
        relative = re.findall(r'\s(?:href|src|poster)="(?![a-z][a-z0-9+.-]*:|//|#)([^"]+)"', text, re.I)
        if relative:
            errors.append(f"{feed.name}：有 {len(relative)} 个相对地址（如 {relative[0]}），scripts/sitebuild/feed_fulltext.py 没有运行或漏改。")
        # 只看条目的网址；正文是全文输出，条目里可能本来就在讲 utm_ 参数（如知乎）
        if re.search(r"<(?:link|guid)\b[^>]*>[^<]*utm_", feed.read_text(encoding="utf-8")):
            errors.append(f"{feed.name}：链接里还有 utm_ 参数，检查 mkdocs.yml 的 rss 设置。")

    if errors:
        raise SystemExit(f"站点检查发现 {len(errors)} 个问题：\n" + "\n".join(errors))
    print(f"已检查站点地图里的 {len(pages)} 个地址：canonical、摘要、侧栏目录数据、信息框时间线都没有问题。")


if __name__ == "__main__":
    main()
