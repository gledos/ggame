"""Turn dated continuation rows inside infoboxes into static timelines."""
import logging
import re
from dataclasses import dataclass
from datetime import datetime
from functools import cache
from xml.etree import ElementTree as ET

from zensical.extensions.emoji import to_svg
from markdown import Extension
from markdown.util import HTML_PLACEHOLDER_RE
from markdown.treeprocessors import Treeprocessor

from category_listing import DOCS, entry_pages

DATE = r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2}(?: [0-9]{2}:[0-9]{2})?)?)?"
# NUL cannot occur in an XML text node. Mark references only in a temporary
# string so a failed row leaves the original elements and backlinks untouched.
REF = "\0"
# Only the prefix is parsed. Markdown has already created the inline elements.
LINE = r"(?:\.\.\.|[-=:w])"
EXPRESSION = re.compile(
    rf"(?P<incoming><?{LINE}|x)?"
    rf"(?:(?:(?P<shape>FD|[CFBRDEN])(?P<tone>[+-])?)?\((?P<label>[^()<>\x02\x03{REF}\n]*)\)|(?P<date>{DATE}))"
    rf"(?P<outgoing>{LINE}>?|x)?(?P<refs>{REF}*)(?: +|$)"
)
WIKI = re.compile(r"\[\[([^\[\]\n]+)\]\]")
FORMATS = {4: "%Y", 7: "%Y-%m", 10: "%Y-%m-%d", 16: "%Y-%m-%d %H:%M"}
LOG = logging.getLogger(__name__)


@dataclass
class Node:
    label: str
    value: str
    refs: list
    children: list
    shape: str = "C"
    tone: str = ""
    incoming: str = ""
    outgoing: str = ""


def parse(cell, single=False, stash=()):
    text = (cell.text or "").lstrip()
    # Python-Markdown stashes <wD(2026)w> as inline HTML. Only unwrap a complete
    # timeline expression at the start of this cell, never arbitrary HTML.
    placeholder = HTML_PLACEHOLDER_RE.match(text)
    if placeholder:
        raw = stash[int(placeholder[1])] if stash else ""
        if not isinstance(raw, str) or not raw.startswith("<w") or not EXPRESSION.fullmatch(raw):
            if single:
                return None
            raise ValueError
        text = raw + text[placeholder.end():]
    for child in cell:
        if child.tag != "sup" or child.find("a[@class='footnote-ref']") is None:
            break
        text += REF + (child.tail or "")
    match = EXPRESSION.match(text)
    if not match or re.match(r"^[0-9]{4} +年[^:]*:", text):
        if single:
            return None
        raise ValueError
    if single and match["date"] and not match["incoming"]:
        # A bare incomplete date such as 2011-06- is also ordinary metadata.
        if not match["outgoing"] or (match["outgoing"] == "-" and not len(cell) and match.end() == len(text)):
            return None
    label = match["date"] or match["label"].strip()
    if re.fullmatch(DATE, label):
        datetime.strptime(label, FORMATS[len(label)])
    count = len(match["refs"])
    value = text[match.end():].split(REF, 1)[0]
    if not label and not (value.strip() or len(cell) > count):
        raise ValueError
    return Node(label, value, cell[:count], cell[count:], match["shape"] or "C",
                match["tone"] or "", match["incoming"] or "", match["outgoing"] or "")


@cache
def wiki_targets():
    targets = {}
    for page in entry_pages():
        name = page.parent.name if page.stem == "index" else page.stem
        targets[name] = None if name in targets else "/" + page.relative_to(DOCS).with_suffix(".html").as_posix()
    return targets


STORES = {
    ":simple-steam:": "Steam", ":simple-battledotnet:": "Battle.net",
    ":custom-site-taptap:": "TapTap", ":simple-appstore:": "App Store",
    ":simple-epicgames:": "Epic Games Store", ":simple-gogdotcom:": "GOG",
    ":simple-googleplay:": "Google Play", ":simple-itchdotio:": "itch.io",
}
SYSTEMS = {
    ":material-microsoft-windows:": "Windows", ":material-apple:": "macOS",
    ":simple-linux:": "Linux", ":material-android:": "Android",
    ":material-apple-ios:": "iOS",
}
ICON_NAMES = STORES | SYSTEMS


def timeline_svg(index, shortname, *args):
    """Remember the shortcode before Zensical replaces it with opaque SVG markup."""
    icon = to_svg(index, shortname, *args)
    if shortname in ICON_NAMES:
        md = args[-1]
        md.treeprocessors["gg_infobox_timeline"].icons[icon] = shortname
    return icon


def icon_run(body, start, icons, allowed):
    end = start
    while end < len(body) and icons.get(body[end]) in allowed:
        end += 1
        if (body[end - 1].tail or "").strip():
            break
    return end


def group_stores(body, icons):
    """Only consume complete store (system) pairs. Leave other prose intact."""
    i = 0
    while i < len(body):
        split = icon_run(body, i, icons, STORES)
        if split == i or (body[split - 1].tail or "").strip() != "(":
            i = max(i + 1, split)
            continue
        end = icon_run(body, split, icons, SYSTEMS)
        tail = (body[end - 1].tail or "").lstrip()
        if end == split or not tail.startswith(")"):
            i = split
            continue
        group = ET.Element("span", {"class": "gg-store-group"})
        group.tail = tail[1:]
        names = []
        for part, children in (("stores", body[i:split]), ("systems", body[split:end])):
            row = ET.SubElement(group, "span", {"class": "gg-" + part})
            for icon in children:
                icon.tail = None
                icon.set("title", icon.get("title") or ICON_NAMES[icons[icon]])
                row.append(icon)
            names.append("、".join(icon.get("title") for icon in children))
        ET.SubElement(group, "span", {"class": "gg-platform-name"}).text = f"{names[0]}（{names[1]}）"
        body[i:end] = [group]
        i += 1


def content(node, text, cell, icons):
    # Move existing inline elements intact, including their tails and footnote IDs.
    body = ET.SubElement(node, "div")
    last = None
    pos = 0
    for match in WIKI.finditer(text):
        url = wiki_targets().get(match[1])
        if not url:
            LOG.warning("信息框内双括号链接没有唯一目标：%s", match[1])
            continue
        if last is None:
            body.text = text[pos:match.start()]
        else:
            last.tail = text[pos:match.start()]
        last = ET.SubElement(body, "a", href=url)
        last.text = match[1]
        pos = match.end()
    if last is None:
        body.text = text
    else:
        last.tail = text[pos:]
    body.extend(cell)
    group_stores(body, icons)
    # The Markdown exporter strips decorative SVGs. Preserve the accessible
    # name of a standalone platform icon alongside it in the same text flow.
    for i in reversed(range(len(body))):
        icon = body[i]
        if icon in icons and not icon.get("title") and not (icon.tail or "").strip():
            icon.set("title", ICON_NAMES[icons[icon]])
        if "twemoji" in icon.get("class", "").split() and icon.get("title"):
            name = ET.Element("span", {"class": "gg-platform-name"})
            name.text = icon.get("title")
            name.tail, icon.tail = icon.tail, None
            body.insert(i + 1, name)


def rail(parent, style, part=""):
    if not style or style == "x":
        return
    attrs = {"class": "gg-rail", "aria-hidden": "true", "data-line": style.strip("<>")}
    if part:
        attrs["data-part"] = part
    if style.startswith("<") or style.endswith(">"):
        attrs["data-fade"] = "up" if style.startswith("<") else "down"
    ET.SubElement(parent, "span", attrs)


def connect(parent, outgoing, incoming):
    """One declaration covers the whole edge. Different declarations meet halfway."""
    if outgoing and incoming and outgoing != incoming:
        rail(parent, outgoing, "first")
        rail(parent, incoming, "second")
    else:
        rail(parent, incoming or outgoing or "-")


def timeline(rows, color, icons, stash=()):
    field = rows[0][0]
    items = []
    try:
        for row in rows:
            item = parse(row[1], single=len(rows) == 1, stash=stash)
            if item is None:
                return False
            items.append(item)
    except ValueError:
        LOG.warning("信息框时间线格式有误，保留原表格：%s", field.text)
        return False

    track = ET.Element("ol", {"class": "gg-history", "data-color": str(color), "role": "list"})
    for i, item in enumerate(items):
        node = ET.SubElement(track, "li", {"data-node": item.shape})
        if item.tone:
            node.set("data-tone", item.tone)
        if not i:
            rail(node, item.incoming, "head")
        if i + 1 < len(items):
            connect(node, item.outgoing, items[i + 1].incoming)
        else:
            rail(node, item.outgoing, "tail")
        if item.label or item.refs:
            line = ET.SubElement(node, "div", {"class": "gg-stamp"})
            if re.fullmatch(DATE, item.label):
                time = ET.SubElement(line, "time", datetime=item.label.replace(" ", "T"))
                time.text = item.label
                if item.shape == "E":
                    time.set("aria-label", "结束日期 " + item.label)
                elif not i and item.incoming.startswith("<"):
                    time.set("aria-label", "此前经历未列出，" + item.label)
            else:
                line.text = item.label
            if item.refs:
                line.extend(item.refs)
                line[-1].tail = None
        if item.value or item.children:
            content(node, item.value, item.children, icons)
    cell = rows[0][1]
    cell.text = None
    cell[:] = [track]
    return True


class InfoboxTimeline(Treeprocessor):
    def __init__(self, md):
        super().__init__(md)
        self.icons = {}

    def boxes(self, root):
        for box in root.iter():
            if box.tag == "div" and "infobox" in box.get("class", "").split():
                yield box.findall("./table/tbody")
            # In a blockquote md_in_html leaves the wrapper as two HTML
            # placeholders. Only accept a table enclosed by that exact pair.
            if box.tag not in ("details", "div", "blockquote"):
                continue
            for i, child in enumerate(box):
                if child.tag != "table" or not 0 < i < len(box) - 1:
                    continue
                if (self.raw(box[i - 1]) == '<div markdown=1 class="infobox">'
                        and self.raw(box[i + 1]) == "</div>"):
                    yield child.findall("tbody")

    def raw(self, element):
        match = HTML_PLACEHOLDER_RE.fullmatch((element.text or "").strip())
        if match and element.tag == "p":
            return self.md.htmlStash.rawHtmlBlocks[int(match[1])]

    def run(self, root):
        icons, self.icons = self.icons, {}
        for bodies in self.boxes(root):
            color = 0
            for body in bodies:
                groups = []
                for row in body:
                    if len(row) == 2 and not len(row[0]) and not (row[0].text or "").strip() and groups:
                        groups[-1].append(row)
                    else:
                        groups.append([row])
                for rows in groups:
                    if len(rows[0]) != 2 or not "".join(rows[0][0].itertext()).strip():
                        continue
                    if timeline(rows, color, icons, self.md.htmlStash.rawHtmlBlocks):
                        color = (color + 1) % 4
                        for row in rows[1:]:
                            body.remove(row)


class TimelineExtension(Extension):
    def extendMarkdown(self, md):
        md.treeprocessors.register(InfoboxTimeline(md), "gg_infobox_timeline", 6)


def makeExtension(**kwargs):
    return TimelineExtension(**kwargs)
