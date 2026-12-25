"""正文图片和长表格的排版（构建后运行）：改写 HTML，页面一打开图片就是最终大小，加载时不跳动。

图片处理只给 <a class="glightbox"> 里的图片和它们所在的表格加类名、加 --w（宽，像素）和 --r（宽高比），
大小由 docs/css/images.css 决定。条目不用改写法：
- 对照表：同一行有两格以上、每格恰好一张图、表头各不相同，表格加 gg-pair；表头末尾括号里的字
  （「吉安娜（修改前）」）变成小标签 gg-ver。查看器 js/image-viewer.js 按同样的规则把一行算作一组。
- 单张图：gg-fit，限宽限高；很高的长截图再加 gg-long，只限宽。独占一段的，段落加 gg-solo，图片居中。
- 提示框、信息框里的图：gg-hold，大小照旧，只提前占位。提示框里独占一段的，段落也加 gg-solo，
  旁边有信息框时缩小排在它左边，不掉到下面。
- 信息框后面的对照表、一到三列的普通表格、视频：套一层（视频是加在自己的容器上）gg-beside，
  在信息框旁边收窄，不整块掉到下面留出空白。
- 普通表格里的图照旧；单列表格例外，也提前占位：大图 gg-wide 铺满一行，小图 gg-slim 原大。
宽高取自 <img> 的 width、height（scripts/image_attrs.py 补的）或内嵌 PNG 的文件头，都没有的不动。

须在 image_attrs.py 之后运行；放在 Pagefind 和 feed_fulltext.py 之后，搜索摘要和订阅里的表头仍带括号。
"""

import base64
import re
import struct
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
VOID = {"img", "br", "hr", "input", "meta", "link", "source", "col", "wbr", "track", "embed", "area"}
LONG = .45  # 宽高比小于这个算长截图，和 image-viewer.js 一致
WIDE = 720  # 单列表格里，不窄于这个的铺满一行


class Node:
    def __init__(self, tag, attrs, start, end, parent):
        self.tag, self.attrs, self.start, self.end, self.parent = tag, attrs, start, end, parent
        self.kids, self.text = [], []  # text：[(文字, 在源码里的位置)]

    def all(self, test):
        for kid in self.kids:
            if test(kid):
                yield kid
            yield from kid.all(test)

    def up(self, test):
        node = self.parent
        while node and not test(node):
            node = node.parent
        return node

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def full_text(self):
        return "".join(t for t, _ in self.text) + "".join(k.full_text() for k in self.kids)


class Tree(HTMLParser):
    """标签树，记着每个开始标签在源码里的位置，好原地改写。"""

    def __init__(self, html):
        super().__init__(convert_charrefs=False)
        self.lines = [0] + [m.end() for m in re.finditer("\n", html)]
        self.root = self.cur = Node("root", {}, 0, 0, None)
        self.feed(html)
        self.close()

    def position(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        self.handle_startendtag(tag, attrs)
        if tag not in VOID:
            self.cur = self.cur.kids[-1]

    def handle_startendtag(self, tag, attrs):
        start = self.position()
        self.cur.kids.append(Node(tag, dict(attrs), start, start + len(self.get_starttag_text()), self.cur))

    def handle_endtag(self, tag):
        node = self.cur
        while node.parent and node.tag != tag:
            node = node.parent
        if node.parent:
            if tag == "table":
                node.close = self.position()
            self.cur = node.parent

    def handle_data(self, data):
        self.cur.text.append((data, self.position()))

    def handle_entityref(self, name):
        self.cur.text.append((unescape(f"&{name};"), None))

    def handle_charref(self, name):
        self.cur.text.append((unescape(f"&#{name};"), None))


def size(img):
    width, height = img.attrs.get("width") or "", img.attrs.get("height") or ""
    if width.isdigit() and height.isdigit() and int(width) and int(height):
        return int(width), int(height)
    png = re.match(r"data:image/png;base64,([\w+/=]{44})", img.attrs.get("src") or "")
    if png:
        w, h = struct.unpack(">II", base64.b64decode(png[1])[16:24])
        width = re.sub(r"px$", "", width)
        return (int(width), round(int(width) * h / w)) if width.isdigit() and int(width) else (w, h)


def split_version(th):
    """「吉安娜（修改前）」→ 名称、版本、这段文字的位置；没有括号时整格都是版本。"""
    for text, start in th.text:
        m = re.match(r"^(.*?)[（(]([^（()）]+)[)）]\s*$", text)
        if m and m[1].strip() and start is not None:
            return m[1], m[2], (start, start + len(text))
    return "", th.full_text().strip(), None


def is_picture(node):
    return node.tag == "a" and "glightbox" in node.classes() and bool(node.kids) and node.kids[0].tag == "img"


def pair_cells(table):
    """对照表里要并排比较的 (列号, 图片链接)，和表头。"""
    rows = list(table.all(lambda n: n.tag == "tr"))
    heads = [k for k in rows[0].kids if k.tag == "th"] if rows else []
    found = []
    for row in rows[1:]:
        cells = []
        for column, td in enumerate(k for k in row.kids if k.tag == "td"):
            pictures = list(td.all(is_picture))
            if len(pictures) == 1:
                cells.append((column, pictures[0]))
        if len(cells) > 1 and all(c < len(heads) for c, _ in cells) \
                and len({split_version(heads[c])[1] for c, _ in cells}) == len(cells):
            found += cells
    return found, heads


def transform(html):
    begin = html.find("<article")
    finish = html.find("</article>", begin)
    if begin < 0 or 'class="glightbox"' not in html[begin:finish]:
        return html
    source = html[begin:finish]
    root = Tree(source).root
    edits = []

    def mark(node, cls, dims=None):
        tag = source[node.start:node.end]
        if 'class="' in tag:
            tag = tag.replace('class="', f'class="{cls} ', 1)
        else:
            tag = f'<{node.tag} class="{cls}"' + tag[len(node.tag) + 1:]
        if dims:
            tag = f'<{node.tag} style="--w:{dims[0]};--r:{dims[0] / dims[1]:.4f}"' + tag[len(node.tag) + 1:]
        edits.append((node.start, node.end, tag))

    def fit(link):
        dims = size(link.kids[0])
        crop = re.search(r"aspect-ratio:\s*([\d.]+)\s*/\s*([\d.]+)", link.kids[0].attrs.get("style") or "")
        if dims and crop:  # 条目里写了裁剪比例，按裁剪后的样子占位
            dims = dims[0], dims[0] * float(crop[2]) / float(crop[1])
        if dims:
            mark(link, "gg-fit gg-long" if dims[0] / dims[1] < LONG else "gg-fit", dims)

    def solo(parent):
        if parent.tag == "p" and len(parent.kids) == 1 and not parent.full_text().strip():
            mark(parent, "gg-solo")

    def beside(node, style=""):
        """给 node 套一层 gg-beside；说明框的 data-context-beside 要写在 article 的直接子元素上，一起挪到外层。"""
        close = source.find("</table>", node.end) + len("</table>")
        context = node.attrs.get("data-context-beside")
        moved = "" if context is None else f' data-context-beside="{context}"'
        edits.append((node.start, node.start, f'<div class="gg-beside"{moved}{style}>'))
        edits.append((close, close, "</div>"))

    # 第一个信息框在源码里的位置；它前面的、信息框里的都不用管
    sidebars = [n.start for n in root.all(lambda n: {"inline", "end"} <= set(n.classes()))]

    def after_sidebar(node):
        return bool(sidebars) and sidebars[0] < node.start \
            and not node.up(lambda n: "inline" in n.classes() or n.tag in ("table", "li"))

    for table in root.all(lambda n: n.tag == "table" and not n.classes()):
        rows = list(table.all(lambda n: n.tag == "tr"))
        columns = max((len(r.kids) for r in rows), default=0)
        if after_sidebar(table) and 0 < columns <= 3 and not pair_cells(table)[0] \
                and not any(table.all(lambda n: n.tag == "video")):  # 视频缩到半栏只剩控制条，照旧排到下面
            beside(table, style=f' style="--cols:{columns}"')
    for video in root.all(lambda n: "video-container" in n.classes()):
        if after_sidebar(video):
            mark(video, "gg-beside")

    done = set()
    for table in root.all(lambda n: n.tag == "table" and not n.classes()):
        cells, heads = pair_cells(table)
        if not cells:
            continue
        mark(table, "gg-pair")
        if after_sidebar(table):
            beside(table)
        for column in sorted({c for c, _ in cells}):
            name, version, where = split_version(heads[column])
            if where:
                edits.append((*where, f'{escape(name)}<span class="gg-ver">{escape(version)}</span>'))
        for _, link in cells:
            fit(link)
            done.add(link)

    for link in root.all(is_picture):
        if link in done:
            continue
        img = link.kids[0]
        dims = size(img)
        style = (img.attrs.get("style") or "").replace(" ", "").rstrip(";")
        if link.up(lambda n: n.tag == "table"):
            row = link.up(lambda n: n.tag == "tr")
            if dims and style in ("", "image-rendering:pixelated") and link.up(lambda n: n.tag == "td") \
                    and sum(k.tag in ("td", "th") for k in row.kids) == 1:
                mark(link, "gg-wide" if dims[0] >= WIDE else "gg-slim", dims)
        elif link.up(lambda n: n.tag in ("details", "aside") or "admonition" in n.classes()):
            # 随亮暗色切换的标志有两张、藏起一张，不能占位
            themed = "#only-" in (img.attrs.get("src") or "") or {"only-light", "only-dark"} & set(img.classes())
            if dims and not themed and "width" not in style:
                mark(link, "gg-hold", dims)
                if not link.up(lambda n: "inline" in n.classes()):
                    solo(link.parent)
        else:
            fit(link)
            solo(link.parent)

    for start, end, text in sorted(edits, key=lambda e: e[:2], reverse=True):
        source = source[:start] + text + source[end:]
    return html[:begin] + source + html[finish:]


# 有图页保留原来的同步加载。无图页把路径交给 image-compare.js，
# 即时换到有图页时再加载。asset_versions.py 会给两个路径都加版本号。
VIEWER_SCRIPTS = re.compile(
    r'(<script src="[^"]*js/image-compare\.js")></script>\s*'
    r'<script src="([^"]*js/image-viewer\.js)"></script>'
)


def wrap_long_tables(html):
    """长表页在首次排版前就提供主题的滚动容器，避免主题搬动表格后整页重排。"""
    begin = html.find("<article")
    finish = html.find("</article>", begin)
    if begin < 0 or finish < 0 or html.count("<tr>", begin, finish) < 500:
        return html
    source = html[begin:finish]
    parts = [html[:begin]]
    cursor = 0
    for table in Tree(source).root.all(lambda node: node.tag == "table"):
        # 自定义、嵌套和已经包装的表格保持原样。
        if table.attrs or "md-typeset__table" in table.parent.classes():
            continue
        if table.up(lambda n: n.tag == "table") or any(table.all(lambda n: n.tag == "table")):
            continue
        close = getattr(table, "close", None)
        if close is None or not source.startswith("</table>", close):
            continue
        parts.extend((source[cursor:table.start],
                      '<div class="md-typeset__scrollwrap"><div class="md-typeset__table">',
                      source[table.start:close + len("</table>")], "</div></div>"))
        cursor = close + len("</table>")
    return "".join(parts) + html[begin + cursor:]


def main() -> None:
    pages = pairs = fits = deferred = 0
    for page in sorted(SITE.rglob("*.html")):
        old = page.read_text(encoding="utf-8")
        new = transform(old)
        if new != old:
            pages += 1
            pairs += new.count('class="gg-pair"')
            fits += new.count('class="gg-fit')
        new = wrap_long_tables(new)
        if not re.search(r'<a\b[^>]*class="[^"]*\bglightbox\b', old):
            new, count = VIEWER_SCRIPTS.subn(r'\1 data-viewer="\2"></script>', new)
            deferred += count
        if new != old:
            page.write_text(new, encoding="utf-8")
    if not deferred:
        raise SystemExit("未找到可延迟加载的图片查看器，请检查脚本顺序和路径")
    if not pages:
        raise SystemExit('没有找到 <a class="glightbox"> 图片，检查 scripts/image_layout.py')
    print(f"image_layout：{pages} 页，{pairs} 个对照表，{fits} 张图排好大小和占位，{deferred} 页按需加载查看器")


if __name__ == "__main__":
    main()
